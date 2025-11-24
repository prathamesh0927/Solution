# Cache System - 45 Minute Interview Guide

## 🎯 Time Breakdown (45 min total)

| Phase | Time | Activity |
|-------|------|----------|
| **Requirements** | 3 min | Clarify scope, confirm patterns |
| **Design Discussion** | 5 min | Whiteboard architecture, explain patterns |
| **Core Implementation** | 25 min | Code the essential components |
| **Demo & Testing** | 7 min | Run examples, explain output |
| **Extensions Discussion** | 5 min | Talk about what you'd add |

---

## 📋 What to Code (Priority Order)

### ✅ MUST CODE (Core - 15 min)

1. **EvictionStrategy Interface** (2 min)
   ```java
   interface EvictionStrategy {
       void recordAccess(String key);
       String evict();
       void remove(String key);
   }
   ```

2. **LRU Implementation** (4 min)
   ```java
   class LRUEviction implements EvictionStrategy {
       private final LinkedHashMap<String, Boolean> order = 
           new LinkedHashMap<>(16, 0.75f, true);
       // 3 methods
   }
   ```

3. **Cache Class** (9 min)
   ```java
   class CacheInterview<V> {
       private Map<String, V> store = new ConcurrentHashMap<>();
       private int maxSize;
       private EvictionStrategy eviction;
       
       // Constructor, set(), get(), delete()
   }
   ```

### ⚡ SHOULD CODE (Patterns - 8 min)

4. **Factory Pattern** (3 min)
   ```java
   class CacheFactory {
       public static <V> CacheInterview<V> create(String type, int size) {
           // Return cache with strategy
       }
   }
   ```

5. **Observer Pattern** (5 min)
   ```java
   interface CacheObserver {
       void onEvent(String eventType, String key);
   }
   
   class MetricsObserver implements CacheObserver {
       // Track hits/misses
   }
   ```

### 💡 NICE TO HAVE (If time - 2 min)

6. **LFU Implementation** (2 min)
   ```java
   class LFUEviction implements EvictionStrategy {
       private Map<String, Integer> freq = new HashMap<>();
       // 3 methods
   }
   ```

---

## 🎨 Whiteboard Sketch (5 min)

```
┌─────────────────────────────────────┐
│      CacheInterview<V>              │
│  ┌──────────────────────────────┐   │
│  │ store: Map<String, V>        │   │
│  │ eviction: EvictionStrategy   │◄──┼─── Strategy Pattern
│  │ observers: List<Observer>    │◄──┼─── Observer Pattern
│  └──────────────────────────────┘   │
└─────────────────────────────────────┘
         ▲
         │
    CacheFactory ◄──────────────────────── Factory Pattern
```

**Say:** "Cache uses Strategy for eviction, Factory for creation, Observer for metrics. All SOLID principles applied."

---

## 💬 Opening Statement (30 sec)

> "I'll design a cache with **3 design patterns**: Strategy for swappable eviction (LRU/LFU), Factory for creation, and Observer for metrics. This follows **SOLID principles** - single responsibility per class, open for extension via interfaces, and dependency inversion with strategy injection. Core operations are O(1) using ConcurrentHashMap."

---

## 🔑 Coding Sequence (25 min)

### Minutes 0-2: EvictionStrategy Interface
```java
interface EvictionStrategy {
    void recordAccess(String key);
    String evict();
    void remove(String key);
}
```
**Say:** "This is the Strategy pattern - different algorithms with same interface."

### Minutes 2-6: LRU Implementation
```java
class LRUEviction implements EvictionStrategy {
    private final LinkedHashMap<String, Boolean> order = 
        new LinkedHashMap<>(16, 0.75f, true);
    
    public void recordAccess(String key) { 
        order.put(key, true); 
    }
    
    public String evict() { 
        String key = order.keySet().iterator().next();
        order.remove(key);
        return key;
    }
    
    public void remove(String key) { 
        order.remove(key); 
    }
}
```
**Say:** "LinkedHashMap with access-order mode. Third parameter true means access order, not insertion order."

### Minutes 6-15: Cache Class
```java
class CacheInterview<V> {
    private final Map<String, V> store = new ConcurrentHashMap<>();
    private final int maxSize;
    private final EvictionStrategy eviction;
    
    public CacheInterview(int maxSize, EvictionStrategy eviction) {
        this.maxSize = maxSize;
        this.eviction = eviction;  // Dependency Inversion
    }
    
    public void set(String key, V value) {
        if (store.size() >= maxSize && !store.containsKey(key)) {
            String evictKey = eviction.evict();
            store.remove(evictKey);
        }
        store.put(key, value);
        eviction.recordAccess(key);
    }
    
    public V get(String key) {
        V value = store.get(key);
        if (value != null) {
            eviction.recordAccess(key);
        }
        return value;
    }
    
    public void delete(String key) {
        store.remove(key);
        eviction.remove(key);
    }
}
```
**Say:** "Constructor takes strategy interface - that's Dependency Inversion. Thread-safe with ConcurrentHashMap."

### Minutes 15-18: Factory Pattern
```java
class CacheFactory {
    public static <V> CacheInterview<V> create(String type, int size) {
        EvictionStrategy strategy = "LFU".equals(type) ? 
            new LFUEviction() : new LRUEviction();
        return new CacheInterview<>(size, strategy);
    }
}
```
**Say:** "Factory encapsulates creation logic. Client just says 'LRU' or 'LFU'."

### Minutes 18-23: Observer Pattern
```java
interface CacheObserver {
    void onEvent(String eventType, String key);
}

class MetricsObserver implements CacheObserver {
    private int hits = 0, misses = 0;
    
    public void onEvent(String eventType, String key) {
        if ("HIT".equals(eventType)) hits++;
        else if ("MISS".equals(eventType)) misses++;
    }
    
    public void printMetrics() {
        System.out.printf("Hits: %d, Misses: %d, Hit Rate: %.2f%%%n", 
            hits, misses, hits * 100.0 / (hits + misses));
    }
}

// Add to Cache class:
private List<CacheObserver> observers = new ArrayList<>();

public void addObserver(CacheObserver observer) { 
    observers.add(observer); 
}

private void notify(String event, String key) {
    for (CacheObserver obs : observers) obs.onEvent(event, key);
}

// Update get() method:
public V get(String key) {
    V value = store.get(key);
    if (value != null) {
        eviction.recordAccess(key);
        notify("HIT", key);  // Add this
    } else {
        notify("MISS", key);  // Add this
    }
    return value;
}
```
**Say:** "Observer decouples monitoring from cache logic. Open/Closed principle."

### Minutes 23-25: Quick Demo
```java
public static void main(String[] args) {
    CacheInterview<String> cache = CacheFactory.create("LRU", 3);
    MetricsObserver metrics = new MetricsObserver();
    cache.addObserver(metrics);
    
    cache.set("a", "1");
    cache.set("b", "2");
    cache.set("c", "3");
    cache.get("a"); // Hit
    cache.set("d", "4"); // Evicts 'b'
    cache.get("b"); // Miss
    
    metrics.printMetrics();
}
```

---

## 🎓 SOLID Principles Explanation (Built into code)

| Principle | Where Applied |
|-----------|---------------|
| **S**RP | Cache, EvictionStrategy, Observer - each has one job |
| **O**CP | Add new strategies without modifying Cache |
| **L**SP | Any EvictionStrategy implementation works |
| **I**SP | Slim interfaces (3 methods each) |
| **D**IP | Cache depends on EvictionStrategy interface |

---

## 💡 What to Say (Not Code)

### If asked about TTL:
> "I'd add a CacheEntry wrapper with expiry timestamp. Check on get() for lazy expiration, plus background ScheduledExecutor for active cleanup."

### If asked about distributed caching:
> "Add consistent hashing for sharding across nodes. Use Redis/Memcached as backend. Keep same interface, add network layer."

### If asked about persistence:
> "Add PersistenceObserver that writes to disk on SET/DELETE. Use write-ahead log for durability. Reload on startup."

### If asked about thread safety:
> "ConcurrentHashMap handles concurrent reads/writes. For stronger consistency, add ReadWriteLock around eviction logic."

### If asked about memory limits:
> "Track entry sizes, evict when memory threshold reached. Use WeakReferences for soft limits."

---

## 🚀 Demo Output (7 min)

```
GET a: 1
GET x: null
GET b: null
Hits: 1, Misses: 2, Hit Rate: 33.33%

=== LFU Test ===
```

**Explain:**
- "First get() is a hit, second is miss (key doesn't exist)"
- "After adding 'd', 'b' was evicted (least recently used)"
- "Metrics tracked via Observer pattern"
- "LFU test shows different strategy in action"

---

## 🎯 Key Talking Points

### Design Patterns (30 sec)
> "Three patterns: **Strategy** for swappable eviction, **Factory** for creation, **Observer** for monitoring. Could add Singleton for config if needed."

### SOLID (30 sec)
> "Each class has one job, strategies are interchangeable, interfaces are slim, and we depend on abstractions not implementations."

### Complexity (15 sec)
> "O(1) get/set with ConcurrentHashMap. LRU eviction is O(1) with LinkedHashMap. LFU is O(n) but can optimize with min-heap."

### Extensibility (15 sec)
> "Add new eviction? Implement interface. Add monitoring? Add observer. No core changes needed."

---

## ⚠️ What NOT to Include (Save Time)

- ❌ TTL/Expiration (mention verbally)
- ❌ Background cleanup thread (mention verbally)
- ❌ Singleton config (unless specifically asked)
- ❌ Complex error handling
- ❌ Extensive validation
- ❌ Multiple data types (keep generic)
- ❌ Persistence layer

---

## 🧠 Memory Hooks

**SFOS** = Strategy, Factory, Observer, (Singleton optional)

**Code Priority**: Interface → LRU → Cache → Factory → Observer

**Time Split**: 15 min core + 8 min patterns + 2 min extras

**SOLID in 5 words**: "One job, swap strategies, slim interfaces"

---

## ✅ Pre-Interview Checklist

- [ ] Can code EvictionStrategy interface in 2 min
- [ ] Can code LRU with LinkedHashMap in 4 min
- [ ] Can code Cache class in 9 min
- [ ] Can explain SOLID with examples
- [ ] Can draw architecture diagram
- [ ] Know what to skip (TTL, cleanup, persistence)
- [ ] Have demo ready to type quickly

---

## 🎬 Opening & Closing

**Opening (30 sec):**
> "I'll build a cache with Strategy, Factory, and Observer patterns following SOLID principles. Core operations are O(1), thread-safe with ConcurrentHashMap, and extensible via interfaces."

**Closing (30 sec):**
> "This design is production-ready with thread safety, extensible via patterns, and follows all SOLID principles. If we had more time, I'd add TTL with background cleanup, persistence with write-ahead log, and distributed caching with consistent hashing."

---

## 🔑 Success Criteria

✅ **Must Have:**
- Strategy pattern with LRU
- Cache class with get/set/delete
- Explain SOLID principles
- O(1) operations

✅ **Should Have:**
- Factory pattern
- Observer pattern for metrics
- Working demo

✅ **Nice to Have:**
- LFU implementation
- Discuss extensions (TTL, distributed, persistence)

**Remember: Better to have clean, working code with 2 patterns than messy code with 4 patterns!**
