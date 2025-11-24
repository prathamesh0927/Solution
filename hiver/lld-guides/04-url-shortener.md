# Design URL Shortener (TinyURL)

**Role:** SDE-2 | **Year:** Jun 2025 | **Source:** LeetCode Discuss

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Shorten URL**: Convert long URL to short code (e.g., `tinyurl.com/abc123`)
- **Redirect**: Short URL → Original URL
- **Custom alias**: User-defined short codes
- **Expiration**: URLs expire after time period
- **Analytics**: Track click count, referrers

### Non-Functional Requirements
- Low latency (<100ms for redirect)
- High availability (99.9%)
- Short code: 6-7 characters
- Handle 1000 requests/sec

### Assumptions
- Short code: alphanumeric (a-z, A-Z, 0-9) = 62 chars
- 7 chars = 62^7 = 3.5 trillion URLs
- Default expiry: 5 years
- Read-heavy system (100:1 read:write ratio)

---

## 2. Entities & Data Models

```java
class URL {
    String id;
    String originalUrl;
    String shortCode;
    String userId;          // null for anonymous
    LocalDateTime createdAt;
    LocalDateTime expiresAt;
    boolean isActive;
}

class URLAnalytics {
    String urlId;
    long clickCount;
    Map<String, Integer> referrers;  // domain → count
    Map<String, Integer> countries;  // country → count
    LocalDateTime lastAccessedAt;
}

class User {
    String id;
    String email;
    int urlCount;
    int customAliasQuota;   // Premium feature
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface URLShortenerService {
    String shortenURL(String longUrl, String userId, String customAlias, int expiryDays);
    String getLongURL(String shortCode);
    boolean deleteURL(String shortCode, String userId);
    URLAnalytics getAnalytics(String shortCode, String userId);
}
```

### Flow: Shorten URL
1. Validate long URL (valid format, reachable)
2. Check if custom alias provided
   - **Yes**: Validate uniqueness, reserve it
   - **No**: Generate short code
3. Check if URL already shortened (optional deduplication)
4. Store mapping in database
5. Return short URL

### Flow: Redirect (GET /{shortCode})
1. Lookup short code in cache
   - **Hit**: Return original URL
   - **Miss**: Query database
2. Check if expired or inactive
   - **Yes**: Return 404
   - **No**: Redirect (HTTP 301/302)
3. Async: Update analytics (click count, referrer)
4. Cache the mapping

### Flow: Generate Short Code
**Approach 1: Counter-based**
```java
long counter = getNextCounter();  // Distributed counter
String shortCode = base62Encode(counter);
```

**Approach 2: Hash-based**
```java
String hash = MD5(longUrl + timestamp);
String shortCode = hash.substring(0, 7);
// Handle collisions
```

**Approach 3: Random + Collision Check**
```java
String shortCode = generateRandom7Chars();
while (exists(shortCode)) {
    shortCode = generateRandom7Chars();
}
```

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE urls (
    id VARCHAR(36) PRIMARY KEY,
    original_url TEXT NOT NULL,
    short_code VARCHAR(10) UNIQUE NOT NULL,
    user_id VARCHAR(36),
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_short_code (short_code),
    INDEX idx_user_id (user_id),
    INDEX idx_expires_at (expires_at)
);

CREATE TABLE url_analytics (
    url_id VARCHAR(36) PRIMARY KEY,
    click_count BIGINT DEFAULT 0,
    last_accessed_at TIMESTAMP,
    FOREIGN KEY (url_id) REFERENCES urls(id)
);

CREATE TABLE url_clicks (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    url_id VARCHAR(36),
    clicked_at TIMESTAMP DEFAULT NOW(),
    referrer VARCHAR(255),
    country VARCHAR(2),
    INDEX idx_url_id (url_id)
);

-- Lookup short code
SELECT original_url, expires_at, is_active 
FROM urls 
WHERE short_code = ? AND is_active = TRUE;

-- Check if expired
SELECT COUNT(*) FROM urls 
WHERE short_code = ? AND expires_at > NOW() AND is_active = TRUE;

-- Get user's URLs
SELECT short_code, original_url, created_at, click_count
FROM urls u
LEFT JOIN url_analytics a ON u.id = a.url_id
WHERE u.user_id = ?
ORDER BY u.created_at DESC;

-- Cleanup expired URLs (batch job)
DELETE FROM urls WHERE expires_at < NOW() AND is_active = TRUE;

-- Top clicked URLs
SELECT u.short_code, u.original_url, a.click_count
FROM urls u
JOIN url_analytics a ON u.id = a.url_id
ORDER BY a.click_count DESC
LIMIT 10;
```

---

## 5. Concurrency Handling

### Problem 1: Duplicate Short Codes
**Scenario**: Two requests generate same short code simultaneously

#### Solution: Database Unique Constraint
```sql
CREATE UNIQUE INDEX idx_short_code ON urls(short_code);
```

```java
public String shortenURL(String longUrl) {
    int retries = 3;
    while (retries > 0) {
        String shortCode = generateShortCode();
        try {
            urlRepository.save(new URL(longUrl, shortCode));
            return shortCode;
        } catch (DuplicateKeyException e) {
            retries--;
        }
    }
    throw new ServiceException("Failed to generate unique code");
}
```

### Problem 2: Counter-based Code Generation
**Scenario**: Distributed counter needs to be thread-safe

#### Solution: Database Sequence
```sql
CREATE SEQUENCE url_counter START WITH 1000000;

SELECT NEXTVAL('url_counter');
```

#### Solution: Redis Atomic Increment
```java
long counter = redisTemplate.opsForValue().increment("url:counter");
String shortCode = base62Encode(counter);
```

#### Solution: Range Allocation
```
Server 1: 1,000,000 - 1,999,999
Server 2: 2,000,000 - 2,999,999
Server 3: 3,000,000 - 3,999,999
```

```java
class RangeAllocator {
    private long currentRange = 1_000_000;
    private long rangeSize = 1_000_000;
    private AtomicLong counter = new AtomicLong(currentRange);
    
    public long getNext() {
        long next = counter.getAndIncrement();
        if (next >= currentRange + rangeSize) {
            synchronized(this) {
                currentRange += rangeSize;
                counter.set(currentRange);
            }
        }
        return next;
    }
}
```

### Problem 3: Analytics Updates
**Scenario**: High-frequency click updates cause contention

#### Solution: Async Queue + Batch Updates
```java
// On redirect
clickQueue.add(new ClickEvent(shortCode, referrer, country));

// Background worker
@Scheduled(fixedDelay = 5000)
public void processClicks() {
    Map<String, Integer> clickCounts = new HashMap<>();
    
    while (!clickQueue.isEmpty()) {
        ClickEvent event = clickQueue.poll();
        clickCounts.merge(event.shortCode, 1, Integer::sum);
    }
    
    // Batch update
    clickCounts.forEach((code, count) -> {
        analyticsRepo.incrementClickCount(code, count);
    });
}
```

---

## 6. State & Validation Logic

### URL States
```
NULL → ACTIVE (on creation)
ACTIVE → EXPIRED (expiry time reached)
ACTIVE → DELETED (user deletes)
```

### Validations
1. **Shorten URL**
   - Valid URL format (regex)
   - Not malicious (blacklist check)
   - Custom alias: 4-20 chars, alphanumeric
   - Custom alias not taken

2. **Redirect**
   - Short code exists
   - Not expired
   - Is active

3. **Delete**
   - User owns the URL
   - URL exists

### Edge Cases
- **Same URL shortened twice**: Return existing short code (optional)
- **Expired URL accessed**: Return 404 or "Link expired" page
- **Custom alias conflicts**: Return error, suggest alternatives
- **Very long URLs**: Truncate or reject (max 2048 chars)
- **Invalid URLs**: Validate before shortening
- **Deleted URL**: Soft delete (is_active = false), don't reuse code

---

## 7. Improvements

### After Core Flow
1. **Caching Strategy**
   - Cache hot short codes in Redis (LRU)
   - Cache hit ratio: 80%+
   - TTL: 1 hour
   - Invalidate on delete

2. **Rate Limiting**
   - Anonymous: 10 URLs/hour
   - Registered: 100 URLs/hour
   - Use token bucket algorithm

3. **Geolocation**
   - Detect user location from IP
   - Redirect to region-specific URL
   - Store country in analytics

4. **QR Code Generation**
   - Generate QR code for short URL
   - Cache QR code image

5. **Link Preview**
   - Fetch Open Graph metadata
   - Show preview before redirect
   - Cache metadata

6. **Abuse Prevention**
   - Blacklist malicious domains
   - CAPTCHA for anonymous users
   - Report spam links

7. **Custom Domains**
   - Premium feature: `brand.short/abc`
   - DNS configuration
   - SSL certificates

8. **A/B Testing**
   - Rotate between multiple URLs
   - Track conversion rates

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 5 min
- APIs + Flows: 12 min
- Short code generation: 10 min
- Concurrency: 12 min
- SQL: 8 min
- Improvements: 8 min

### Key Points to Emphasize
- Short code generation strategy (counter vs hash vs random)
- Base62 encoding (62^7 = 3.5T combinations)
- Unique constraint prevents duplicates
- Caching for read-heavy workload
- Async analytics updates

### Common Mistakes
- Not handling short code collisions
- Missing expiration logic
- Forgetting to validate URLs
- Not considering cache invalidation
- Overcomplicating short code generation

### Quick Math
- 6 chars: 62^6 = 56B URLs
- 7 chars: 62^7 = 3.5T URLs
- 1000 URLs/sec = 86M URLs/day
- 7 chars lasts: 3.5T / 86M = 40,000+ days
