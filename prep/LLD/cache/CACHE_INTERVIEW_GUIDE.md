# Redis-like Cache System - Interview Guide

## 🎯 Quick Overview (30 seconds)
Built a **Redis-like cache** with 4 design patterns (Strategy, Factory, Observer, Singleton) and all 5 SOLID principles. Supports LRU/LFU/FIFO eviction, TTL expiration, and real-time metrics.

---

## 📋 System Components (SFOS Framework)

### **S** - Strategy Pattern (Eviction Policies)
- **LRU** (Least Recently Used) - LinkedHashMap with access order
- **LFU** (Least Frequently Used) - Frequency counter map
- **FIFO** (First In First Out) - Queue-based

### **F** - Factory Pattern
- `CacheFactory.createCache(type, size)` - Creates cache with chosen strategy
- Encapsulates object creation logic

### **O** - Observer Pattern
- `LoggingObserver` - Logs all cache events
- `MetricsObserver` - Tracks hits, misses, evictions
- Real-time event notifications

### **S** - Singleton Pattern
- `CacheConfig` - Global configuration management
- Thread-safe lazy initialization

---

## 🔧 Core Redis Operations

| Operation | Description | Time Complexity |
|-----------|-------------|-----------------|
| `set(key, value)` | Store key-value pair | O(1) |
| `set(key, value, ttl)` | Store with expiration | O(1) |
| `get(key)` | Retrieve value | O(1) |
| `delete(key)` | Remove entry | O(1) |
| `exists(key)` | Check if key exists | O(1) |
| `keys()` | Get all keys | O(n) |
| `ttl(key)` | Time to live in seconds | O(1) |
| `expire(key, seconds)` | Set expiration | O(1) |
| `clear()` | Remove all entries | O(1) |

---

## 🎨 SOLID Principles Applied

### **S** - Single Responsibility Principle
- `Cache` - Core cache operations
- `EvictionStrategy` - Eviction logic only
- `CacheObserver` - Event handling only
- `CacheEntry` - Entry metadata management

### **O** - Open/Closed Principle
- Add new eviction strategies without modifying Cache class
- Extend observers without changing core logic

### **L** - Liskov Substitution Principle
- Any `EvictionStrategy` implementation can replace another
- All strategies honor the same contract

### **I** - Interface Segregation Principle
- `EvictionStrategy` - Only eviction methods
- `CacheObserver` - Only event handling method
- No fat interfaces with unused methods

### **D** - Dependency Inversion Principle
- Cache depends on `EvictionStrategy` interface, not concrete classes
- Constructor injection for strategy pattern

---

## 🧠 Memory Hooks & Shortcuts

### **SFOS** - Design Patterns
- **S**trategy - Eviction algorithms (LRU/LFU/FIFO)
- **F**actory - Cache creation
- **O**bserver - Event notifications
- **S**ingleton - Config management

### **SOLID** - Remember as "SOLID Cache"
- **S**ingle job per class
- **O**pen for extension (new strategies)
- **L**iskov swap strategies
- **I**nterface slim (no bloat)
- **D**epend on abstractions

### **GET-SET-DEL** - Core Operations
- **GET** - Retrieve (check expiry, record access)
- **SET** - Store (evict if full, notify observers)
- **DEL** - Remove (update strategy, notify)

### **TTL-EVT-MTR** - Advanced Features
- **TTL** - Time To Live (expire, ttl methods)
- **EVT** - Events (Observer pattern)
- **MTR** - Metrics (hit rate, evictions)

---

## 💡 Interview Talking Points

### 1. **Why Strategy Pattern for Eviction?**
> "Different use cases need different eviction policies. LRU for general caching, LFU for hot data, FIFO for simple queues. Strategy pattern lets us swap algorithms at runtime without changing cache logic."

### 2. **How does LRU work?**
> "LinkedHashMap with access-order mode. When we access a key, it moves to the end. Eviction removes the first entry (least recently used)."

### 3. **Thread Safety?**
> "ConcurrentHashMap for store, CopyOnWriteArrayList for observers. Handles concurrent reads/writes safely."

### 4. **TTL Implementation?**
> "Each entry stores expiry timestamp. Background ScheduledExecutorService runs cleanup every second. Also check on get() for lazy expiration."

### 5. **Observer Pattern Benefits?**
> "Decouples cache logic from monitoring. Can add logging, metrics, alerting without touching core code. Open/Closed principle in action."

### 6. **Why Factory Pattern?**
> "Centralizes cache creation logic. Client just says 'LRU' or 'LFU', factory handles strategy instantiation. Makes testing easier too."

### 7. **Singleton for Config?**
> "Global settings like maxSize, defaultTTL should be consistent across all caches. Singleton ensures single source of truth."

### 8. **How to extend?**
> "Add new eviction strategy? Implement EvictionStrategy interface. Add new observer? Implement CacheObserver. No core changes needed."

---

## 🚀 Quick Demo Flow

```java
// 1. Configure (Singleton)
CacheConfig.getInstance().setMaxSize(5);

// 2. Create (Factory)
Cache<String> cache = CacheFactory.createCache("LRU", 5);

// 3. Observe (Observer)
cache.addObserver(new MetricsObserver());

// 4. Use (Strategy in action)
cache.set("key1", "value1", 60L); // 60s TTL
String val = cache.get("key1");   // LRU records access
cache.delete("key1");              // Eviction strategy updated
```

---

## 📊 Complexity Analysis

| Component | Space | Time (avg) |
|-----------|-------|------------|
| Cache Store | O(n) | O(1) get/set |
| LRU Strategy | O(n) | O(1) evict |
| LFU Strategy | O(n) | O(n) evict |
| FIFO Strategy | O(n) | O(1) evict |
| Observer List | O(m) | O(m) notify |

*n = cache size, m = number of observers*

---

## 🎯 Key Differentiators

1. **Multiple Eviction Strategies** - Not just LRU
2. **Observer Pattern** - Real-time monitoring
3. **TTL with Background Cleanup** - Automatic expiration
4. **SOLID Principles** - Clean, extensible design
5. **Thread-Safe** - Production-ready concurrency

---

## 🔍 Common Follow-up Questions

### Q: How would you add distributed caching?
> "Add a `DistributedCache` wrapper using consistent hashing for sharding. Use Redis/Memcached as backend. Keep same interface, add network layer."

### Q: How to handle cache stampede?
> "Add mutex/semaphore in get() for missing keys. First thread fetches, others wait. Or use probabilistic early expiration."

### Q: Memory management?
> "Add memory-based eviction (not just count). Track entry sizes, evict when memory threshold reached. Use WeakReferences for soft limits."

### Q: Persistence?
> "Add `PersistenceObserver` that writes to disk on SET/DELETE. On startup, reload from disk. Use write-ahead log for durability."

### Q: How to test?
> "Mock EvictionStrategy for unit tests. Test each strategy separately. Use CountDownLatch for async cleanup testing."

---

## 📝 Code Structure Shorthand

```
EvictionStrategy (I)
├── LRUEvictionStrategy (LinkedHashMap)
├── LFUEvictionStrategy (frequency map)
└── FIFOEvictionStrategy (Queue)

CacheObserver (I)
├── LoggingObserver
└── MetricsObserver

CacheFactory (static)
└── createCache(type, size)

CacheConfig (Singleton)
└── getInstance()

Cache<V> (main)
├── store: ConcurrentHashMap
├── evictionStrategy: EvictionStrategy
├── observers: List<CacheObserver>
└── cleanupExecutor: ScheduledExecutorService
```

---

## 🎓 Interview Cheat Sheet

**Opening Statement:**
> "I designed a Redis-like cache with 4 design patterns and SOLID principles. It supports multiple eviction strategies, TTL expiration, and real-time metrics through the observer pattern."

**When asked about design patterns:**
> "SFOS - Strategy for eviction, Factory for creation, Observer for monitoring, Singleton for config."

**When asked about SOLID:**
> "Each class has one job, strategies are swappable, interfaces are focused, and we depend on abstractions not implementations."

**When asked about scalability:**
> "Thread-safe with ConcurrentHashMap, O(1) operations, background cleanup, and extensible through patterns."

**Closing:**
> "The design is production-ready, testable, and easily extensible for new requirements like distributed caching or persistence."

---

## 🔑 Key Takeaways

1. **Design Patterns** = Flexibility + Maintainability
2. **SOLID Principles** = Clean + Extensible Code
3. **Redis Operations** = Industry-standard API
4. **Thread Safety** = Production-ready
5. **Observability** = Metrics + Logging built-in

**Remember:** SFOS patterns + SOLID principles + Redis API = Interview Success! 🎉
