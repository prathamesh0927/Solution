# Design a Cache Client (Redis-like)

**Role:** SDE-2 | **Year:** Oct 2025 | **Source:** X Post

---

## 1. Requirements + Assumptions

### Functional Requirements
- **GET(key)** - Retrieve value by key
- **SET(key, value)** - Store key-value pair
- **DELETE(key)** - Remove key-value pair
- **SET with TTL** - Auto-expire keys after time
- **Eviction Policy** - LRU/LFU when capacity reached

### Non-Functional Requirements
- O(1) operations for GET/SET
- Thread-safe operations
- Memory-bounded (max capacity)

### Assumptions
- Single machine, in-memory storage
- Keys are strings, values are objects
- Default capacity: 1000 entries
- TTL in seconds (optional)

---

## 2. Entities & Data Models

```java
class CacheEntry {
    String key;
    Object value;
    long expiryTime;  // -1 for no expiry
    long lastAccessTime;
    int accessCount;
}

class Cache {
    int capacity;
    Map<String, CacheEntry> store;
    EvictionPolicy evictionPolicy;
}

interface EvictionPolicy {
    void onAccess(String key);
    String evict();
}

class LRUPolicy implements EvictionPolicy {
    LinkedHashMap<String, Long> accessOrder;
}

class LFUPolicy implements EvictionPolicy {
    Map<String, Integer> frequency;
    TreeMap<Integer, Set<String>> freqBuckets;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface CacheClient {
    Object get(String key);
    void set(String key, Object value);
    void set(String key, Object value, int ttlSeconds);
    boolean delete(String key);
    void clear();
    int size();
}
```

### Flow: SET Operation
1. Check if key exists
   - If exists: Update value, reset TTL/access time
   - If new: Check capacity
2. If at capacity: Evict using policy
3. Store entry in map
4. Update eviction policy metadata
5. Return success

### Flow: GET Operation
1. Check if key exists
2. Check if expired (current_time > expiryTime)
   - If expired: Delete and return null
3. Update access metadata (LRU/LFU)
4. Return value

### Flow: Eviction
1. Policy selects victim key
2. Remove from store
3. Update policy metadata
4. Free memory

---

## 4. SQL / Query Comfort

Not applicable (in-memory system). But if persistence needed:

```sql
-- Store cache snapshots
CREATE TABLE cache_entries (
    key VARCHAR(255) PRIMARY KEY,
    value TEXT,
    expiry_time BIGINT,
    created_at TIMESTAMP
);

-- Query non-expired entries
SELECT key, value FROM cache_entries 
WHERE expiry_time = -1 OR expiry_time > UNIX_TIMESTAMP();

-- Cleanup expired
DELETE FROM cache_entries WHERE expiry_time > 0 AND expiry_time < UNIX_TIMESTAMP();
```

---

## 5. Concurrency Handling

### Problem Areas
- **Race condition**: Two threads SET same key simultaneously
- **Eviction conflict**: Thread A evicts while Thread B reads
- **TTL expiry**: Multiple threads checking expiry

### Solutions

#### Approach 1: Synchronized Methods
```java
public synchronized Object get(String key) { ... }
public synchronized void set(String key, Object value) { ... }
```
**Pros:** Simple, safe  
**Cons:** Low throughput, single lock bottleneck

#### Approach 2: ReadWriteLock
```java
private ReadWriteLock lock = new ReentrantReadWriteLock();

public Object get(String key) {
    lock.readLock().lock();
    try { ... } finally { lock.readLock().unlock(); }
}

public void set(String key, Object value) {
    lock.writeLock().lock();
    try { ... } finally { lock.writeLock().unlock(); }
}
```
**Pros:** Multiple readers, better throughput  
**Cons:** Writers still block all

#### Approach 3: ConcurrentHashMap + Fine-grained Locking
```java
private ConcurrentHashMap<String, CacheEntry> store;
private ConcurrentHashMap<String, ReentrantLock> keyLocks;

public Object get(String key) {
    CacheEntry entry = store.get(key);
    if (entry != null && !isExpired(entry)) {
        updateAccessMetadata(key);
        return entry.value;
    }
    return null;
}
```
**Pros:** High concurrency, key-level locking  
**Cons:** More complex

---

## 6. State & Validation Logic

### State Transitions
```
NULL → ACTIVE (on SET)
ACTIVE → EXPIRED (TTL reached)
ACTIVE → EVICTED (capacity full)
ACTIVE → DELETED (explicit DELETE)
```

### Validations
- **SET**: Key not null, value not null
- **GET**: Check expiry before returning
- **Eviction**: Only evict non-expired entries
- **TTL**: Must be positive or -1 (no expiry)

### Edge Cases
- GET on expired key → Delete + return null
- SET on full cache → Evict first
- DELETE non-existent key → Return false
- Concurrent SET same key → Last write wins
- TTL = 0 → Immediate expiry (don't store)

---

## 7. Improvements

### After Core Flow
1. **Background TTL Cleanup**
   - Periodic thread scans for expired entries
   - Avoids lazy deletion overhead

2. **Tiered Eviction**
   - Hot tier (frequently accessed)
   - Cold tier (rarely accessed)
   - Evict from cold first

3. **Write-behind Persistence**
   - Async writes to disk
   - Recover on restart

4. **Bloom Filter for Negative Lookups**
   - Quick check if key never existed
   - Saves map lookup

5. **Metrics & Monitoring**
   - Hit/miss ratio
   - Eviction rate
   - Average latency

6. **Partitioning/Sharding**
   - Multiple cache instances
   - Hash-based key distribution
   - Better parallelism

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- APIs + Flows: 15 min
- Concurrency: 15 min
- Edge cases: 10 min
- Improvements: 7 min

### Key Points to Emphasize
- O(1) operations using HashMap
- Eviction policy choice (LRU simpler, LFU more accurate)
- Concurrency strategy (ReadWriteLock good balance)
- TTL handling (lazy vs eager deletion)

### Common Mistakes
- Forgetting TTL expiry checks
- Not handling capacity limits
- Missing thread safety
- Overcomplicating eviction logic
