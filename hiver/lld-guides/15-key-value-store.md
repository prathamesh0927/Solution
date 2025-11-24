# Design In-Memory Key-Value Store

**Role:** SDE-2 | **Year:** Jul 2024 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **GET(key)**: Retrieve value
- **PUT(key, value)**: Store key-value
- **DELETE(key)**: Remove key
- **TTL support**: Auto-expire keys
- **Transactions**: MULTI/EXEC (atomic operations)
- **Data types**: String, List, Set, Hash

### Non-Functional Requirements
- O(1) operations
- Thread-safe
- Persistent (optional)
- Handle 100K ops/sec

### Assumptions
- In-memory storage
- Single machine initially
- Keys: Strings, Values: Objects

---

## 2. Entities & Data Models

```java
class KeyValueStore {
    ConcurrentHashMap<String, Entry> store;
    ScheduledExecutorService expiryService;
}

class Entry {
    Object value;
    long expiryTime;  // -1 for no expiry
    DataType type;
}

enum DataType { STRING, LIST, SET, HASH }

interface Command {
    Object execute(KeyValueStore store);
}

class Transaction {
    List<Command> commands;
    boolean isExecuting;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface KVStore {
    void put(String key, Object value);
    void put(String key, Object value, int ttlSeconds);
    Object get(String key);
    boolean delete(String key);
    boolean exists(String key);
    
    // List operations
    void lpush(String key, Object value);
    Object lpop(String key);
    
    // Set operations
    void sadd(String key, Object value);
    Set<Object> smembers(String key);
    
    // Hash operations
    void hset(String key, String field, Object value);
    Object hget(String key, String field);
    
    // Transactions
    void multi();
    List<Object> exec();
}
```

### Flow: PUT with TTL
```java
public void put(String key, Object value, int ttlSeconds) {
    long expiryTime = System.currentTimeMillis() + ttlSeconds * 1000;
    Entry entry = new Entry(value, expiryTime, DataType.STRING);
    store.put(key, entry);
    
    // Schedule expiry
    scheduleExpiry(key, ttlSeconds);
}

private void scheduleExpiry(String key, int ttlSeconds) {
    expiryService.schedule(() -> {
        Entry entry = store.get(key);
        if (entry != null && entry.expiryTime <= System.currentTimeMillis()) {
            store.remove(key);
        }
    }, ttlSeconds, TimeUnit.SECONDS);
}
```

### Flow: GET
```java
public Object get(String key) {
    Entry entry = store.get(key);
    
    if (entry == null) return null;
    
    // Check expiry
    if (entry.expiryTime != -1 && entry.expiryTime <= System.currentTimeMillis()) {
        store.remove(key);
        return null;
    }
    
    return entry.value;
}
```

### Flow: Transactions
```java
private ThreadLocal<Transaction> currentTransaction = new ThreadLocal<>();

public void multi() {
    currentTransaction.set(new Transaction());
}

public void put(String key, Object value) {
    Transaction txn = currentTransaction.get();
    if (txn != null) {
        txn.commands.add(new PutCommand(key, value));
    } else {
        store.put(key, new Entry(value, -1, DataType.STRING));
    }
}

public List<Object> exec() {
    Transaction txn = currentTransaction.get();
    if (txn == null) throw new IllegalStateException("No transaction");
    
    List<Object> results = new ArrayList<>();
    synchronized (store) {  // Atomic execution
        for (Command cmd : txn.commands) {
            results.add(cmd.execute(this));
        }
    }
    
    currentTransaction.remove();
    return results;
}
```

---

## 4. SQL / Query Comfort

For persistence (optional):

```sql
CREATE TABLE kv_store (
    key VARCHAR(255) PRIMARY KEY,
    value BLOB,
    data_type VARCHAR(20),
    expiry_time BIGINT,
    INDEX idx_expiry (expiry_time)
);

-- Snapshot to disk
INSERT INTO kv_store (key, value, data_type, expiry_time)
VALUES (?, ?, ?, ?)
ON DUPLICATE KEY UPDATE value = ?, expiry_time = ?;

-- Load from disk
SELECT key, value, data_type, expiry_time
FROM kv_store
WHERE expiry_time = -1 OR expiry_time > UNIX_TIMESTAMP() * 1000;

-- Cleanup expired
DELETE FROM kv_store WHERE expiry_time > 0 AND expiry_time < UNIX_TIMESTAMP() * 1000;
```

---

## 5. Concurrency Handling

### Problem: Concurrent PUT/DELETE
**Solution: ConcurrentHashMap**
```java
private ConcurrentHashMap<String, Entry> store = new ConcurrentHashMap<>();

// Atomic operations
store.put(key, entry);
store.remove(key);
store.computeIfPresent(key, (k, v) -> newValue);
```

### Problem: Check-Then-Act Race
```java
// BAD: Race condition
if (!store.containsKey(key)) {
    store.put(key, value);
}

// GOOD: Atomic
store.putIfAbsent(key, value);
```

### Problem: Transaction Isolation
**Solution: Lock During EXEC**
```java
public List<Object> exec() {
    synchronized (store) {
        // Execute all commands atomically
    }
}
```

---

## 6. State & Validation Logic

### Entry States
```
NULL → ACTIVE (PUT)
ACTIVE → EXPIRED (TTL reached)
ACTIVE → DELETED (DELETE)
```

### Validations
- Key not null/empty
- Value not null
- TTL positive

### Edge Cases
- **Expired key GET**: Return null, delete
- **PUT existing key**: Overwrite
- **DELETE non-existent**: Return false
- **Transaction abort**: Discard commands
- **Memory full**: Eviction policy (LRU)

---

## 7. Improvements

1. **Persistence**: AOF (Append-Only File) or RDB snapshots
2. **Replication**: Master-slave for HA
3. **Partitioning**: Consistent hashing
4. **Pub/Sub**: Message channels
5. **Lua Scripting**: Custom atomic operations
6. **Cluster Mode**: Distributed KV store

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 7 min
- Core operations: 10 min
- TTL: 8 min
- Transactions: 10 min
- Concurrency: 12 min
- Improvements: 8 min

### Key Points
- **ConcurrentHashMap** for thread safety
- **TTL with scheduled cleanup**
- **Transactions** (MULTI/EXEC)
- **Data types** (String, List, Set, Hash)
- **O(1) operations**

### Common Mistakes
- Not handling expiry
- Missing thread safety
- Synchronous expiry checks (use scheduled task)
- No transaction support
