# Design Rate Limiter (Token Bucket / Leaky Bucket)

**Role:** SDE-3 | **Year:** Feb 2025 | **Source:** X

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Limit requests** per user/IP/API key
- **Multiple strategies**: Token Bucket, Fixed Window, Sliding Window
- **Distributed**: Work across multiple servers
- **Configurable**: Different limits per endpoint

### Non-Functional Requirements
- Low latency (<10ms overhead)
- High throughput (100K requests/sec)
- Fault-tolerant

### Assumptions
- Default: 100 requests per minute per user
- Redis for distributed state
- Return 429 when exceeded

---

## 2. Entities & Data Models

```java
class RateLimitRule {
    String endpoint;
    int maxRequests;
    int windowSeconds;
    RateLimitStrategy strategy;
}

enum RateLimitStrategy {
    TOKEN_BUCKET, FIXED_WINDOW, SLIDING_WINDOW
}

class RateLimitResponse {
    boolean allowed;
    int remainingRequests;
    long retryAfterSeconds;
}
```

---

## 3. APIs + Flow Design

```java
interface RateLimiter {
    RateLimitResponse allowRequest(String userId, String endpoint);
}
```

### Flow: Check Rate Limit
1. Extract user ID
2. Get rate limit rule
3. Apply algorithm
4. Return allowed/denied with remaining count

---

## 4. Rate Limiting Algorithms

### Token Bucket
Bucket holds tokens. Requests consume tokens. Refill at constant rate.

**Redis Lua:**
```lua
local tokens = redis.call('GET', key) or capacity
local elapsed = now - last_refill
tokens = math.min(capacity, tokens + elapsed * refill_rate)

if tokens > 0 then
    tokens = tokens - 1
    redis.call('SET', key, tokens)
    return 1
else
    return 0
end
```

**Pros**: Smooth, allows bursts | **Cons**: Complex refill

### Fixed Window Counter
Count requests in fixed windows (10:00-10:01).

```java
long window = now / windowSeconds;
String key = userId + ":" + window;
int count = redis.incr(key);
redis.expire(key, windowSeconds * 2);
return count <= maxRequests;
```

**Pros**: Simple | **Cons**: Burst at boundaries

### Sliding Window Counter (Recommended)
Weighted average of current + previous window.

```java
long currentWindow = now / windowSeconds;
int currentCount = redis.get(userId + ":" + currentWindow);
int previousCount = redis.get(userId + ":" + (currentWindow - 1));

double weight = 1 - (now % windowSeconds) / windowSeconds;
double estimated = previousCount * weight + currentCount;

if (estimated < maxRequests) {
    redis.incr(userId + ":" + currentWindow);
    return true;
}
```

**Pros**: Accurate, efficient | **Cons**: Slightly complex

---

## 5. SQL / Query Comfort

```sql
CREATE TABLE rate_limit_violations (
    user_id VARCHAR(36),
    endpoint VARCHAR(255),
    timestamp TIMESTAMP,
    INDEX idx_user_time (user_id, timestamp)
);

-- Top violators
SELECT user_id, COUNT(*) as count
FROM rate_limit_violations
WHERE timestamp > NOW() - INTERVAL 1 DAY
GROUP BY user_id
ORDER BY count DESC;
```

---

## 6. Concurrency Handling

### Problem: Race in Counter Increment

**Solution: Lua Script (Atomic)**
```lua
local count = redis.call('GET', key) or 0
if tonumber(count) < max_requests then
    redis.call('INCR', key)
    redis.call('EXPIRE', key, window)
    return 1
else
    return 0
end
```

**Why**: Lua scripts execute atomically in Redis.

---

## 7. State & Validation Logic

### Edge Cases
- **Redis down**: Fail open (allow) or closed (deny)?
- **Clock skew**: Use Redis time
- **Key expiration**: TTL = 2x window
- **Burst traffic**: Token bucket best

---

## 8. Improvements

1. **Tiered Limits**: Free (100/min), Pro (1000/min)
2. **Dynamic Limits**: Adjust based on behavior
3. **Weighted Costs**: Expensive ops = more tokens
4. **Monitoring**: Track 429 rate, alert on spikes
5. **Client Headers**: Return X-RateLimit-Remaining

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Algorithms: 15 min
- Implementation: 15 min
- Concurrency: 12 min
- Edge cases: 8 min
- Improvements: 5 min

### Key Points
- **Sliding Window Counter** best balance
- **Redis Lua** for atomicity
- **Fail open vs closed** trade-off
- **Distributed via Redis**

### Algorithm Comparison

| Algorithm | Accuracy | Memory | Bursts |
|-----------|----------|--------|--------|
| Token Bucket | Good | Low | Yes |
| Fixed Window | Poor | Low | No |
| Sliding Counter | Good | Low | Yes |

**Recommendation**: Sliding Window Counter
