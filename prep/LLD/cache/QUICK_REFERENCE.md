# Cache System - Quick Reference & Memory Hooks

## 🎯 30-Second Pitch
"Redis-like cache with **SFOS patterns** (Strategy/Factory/Observer/Singleton) and **SOLID principles**. Supports LRU/LFU/FIFO eviction, TTL expiration, and real-time metrics."

---

## 🧠 Memory Mnemonics

### **SFOS** - Design Patterns
```
S - Strategy    → Eviction algorithms (swap LRU/LFU/FIFO)
F - Factory     → Cache creation (createCache)
O - Observer    → Event notifications (metrics/logging)
S - Singleton   → Config management (getInstance)
```

### **SOLID** Principles
```
S - Single Responsibility  → Each class = one job
O - Open/Closed           → Add strategies without modifying Cache
L - Liskov Substitution   → Swap any EvictionStrategy
I - Interface Segregation → Slim interfaces (no bloat)
D - Dependency Inversion  → Depend on abstractions
```

### **LRU-LFU-FIFO** - Eviction Strategies
```
LRU  → LinkedHashMap (access order) → "Last Recently Used"
LFU  → Frequency Map (count access) → "Least Frequently Used"
FIFO → Queue (insertion order)      → "First In First Out"
```

### **GET-SET-DEL** - Core Operations
```
GET → Retrieve + check expiry + record access
SET → Store + evict if full + notify observers
DEL → Remove + update strategy + notify
```

### **TTL-EVT-MTR** - Advanced Features
```
TTL → Time To Live (expire/ttl methods)
EVT → Events (Observer pattern notifications)
MTR → Metrics (hit rate, evictions, expirations)
```

---

## 📋 Component Checklist

### ✅ Patterns Implemented
- [x] **Strategy** - 3 eviction algorithms
- [x] **Factory** - CacheFactory.createCache()
- [x] **Observer** - LoggingObserver, MetricsObserver
- [x] **Singleton** - CacheConfig.getInstance()

### ✅ SOLID Principles
- [x] **SRP** - Separate classes for cache, strategy, observer, entry
- [x] **OCP** - Extensible via interfaces
- [x] **LSP** - Strategies are interchangeable
- [x] **ISP** - Focused interfaces
- [x] **DIP** - Constructor injection of strategy

### ✅ Redis Operations
- [x] set(key, value) / set(key, value, ttl)
- [x] get(key)
- [x] delete(key)
- [x] exists(key)
- [x] keys()
- [x] expire(key, seconds)
- [x] ttl(key)
- [x] clear()

### ✅ Production Features
- [x] Thread-safe (ConcurrentHashMap)
- [x] Background cleanup (ScheduledExecutorService)
- [x] Lazy + Active expiration
- [x] Real-time metrics
- [x] Event logging

---

## 🎨 Visual Structure

```
┌─────────────────────────────────────────────────────────┐
│                    Cache<V>                             │
│  ┌─────────────────────────────────────────────────┐   │
│  │ store: ConcurrentHashMap<String, CacheEntry<V>> │   │
│  │ evictionStrategy: EvictionStrategy              │   │
│  │ observers: List<CacheObserver>                  │   │
│  │ cleanupExecutor: ScheduledExecutorService       │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
           │                    │                    │
           ▼                    ▼                    ▼
    ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
    │EvictionStrategy│   │CacheObserver │   │ CacheEntry   │
    └──────────────┘   └──────────────┘   └──────────────┘
           │                    │                    │
    ┌──────┴──────┐      ┌──────┴──────┐      ┌──────┴──────┐
    │ LRU  LFU    │      │ Logging     │      │ value       │
    │ FIFO        │      │ Metrics     │      │ expiryTime  │
    └─────────────┘      └─────────────┘      └─────────────┘
```

---

## 💬 Interview Talking Points

### Opening (10 sec)
> "Built a Redis-like cache with 4 design patterns and SOLID principles."

### Design Patterns (20 sec)
> "Strategy for swappable eviction (LRU/LFU/FIFO), Factory for creation, Observer for monitoring, Singleton for config."

### SOLID (20 sec)
> "Each class has one job, open for extension via interfaces, strategies are interchangeable, no fat interfaces, depends on abstractions."

### Key Features (20 sec)
> "Thread-safe with ConcurrentHashMap, O(1) operations, TTL with background cleanup, real-time metrics, production-ready."

### Extensibility (10 sec)
> "Add new eviction? Implement interface. Add monitoring? Add observer. No core changes needed."

---

## 🔑 Code Snippets to Remember

### 1. Strategy Pattern
```java
interface EvictionStrategy {
    void recordAccess(String key);
    String evict();
    void remove(String key);
}
```

### 2. Factory Pattern
```java
CacheFactory.createCache("LRU", 100);
```

### 3. Observer Pattern
```java
cache.addObserver(new MetricsObserver());
```

### 4. Singleton Pattern
```java
CacheConfig.getInstance().setMaxSize(100);
```

### 5. Dependency Inversion
```java
public Cache(int maxSize, EvictionStrategy evictionStrategy) {
    this.evictionStrategy = evictionStrategy; // Abstraction
}
```

---

## 📊 Complexity Quick Reference

| Operation | Time | Space |
|-----------|------|-------|
| get/set/delete | O(1) | O(n) |
| LRU evict | O(1) | O(n) |
| LFU evict | O(n) | O(n) |
| FIFO evict | O(1) | O(n) |
| Notify observers | O(m) | O(m) |

*n = cache size, m = observers*

---

## 🎯 Common Questions & Answers

**Q: Why Strategy Pattern?**
> "Different use cases need different eviction. Strategy lets us swap at runtime."

**Q: How does LRU work?**
> "LinkedHashMap with access-order. Last accessed moves to end, evict from front."

**Q: Thread safety?**
> "ConcurrentHashMap for store, CopyOnWriteArrayList for observers."

**Q: TTL implementation?**
> "Background cleanup every second + lazy check on get()."

**Q: Why Observer?**
> "Decouples monitoring from cache logic. Add metrics/logging without touching core."

**Q: Scalability?**
> "Add distributed layer with consistent hashing. Keep same interface."

---

## 🚀 Demo Flow (Copy-Paste Ready)

```java
// 1. Configure
CacheConfig.getInstance().setMaxSize(5);

// 2. Create
Cache<String> cache = CacheFactory.createCache("LRU", 5);

// 3. Observe
MetricsObserver metrics = new MetricsObserver();
cache.addObserver(metrics);
cache.addObserver(new LoggingObserver());

// 4. Use
cache.set("user:1", "Alice", 60L);  // 60s TTL
cache.get("user:1");                // Hit
cache.get("user:999");              // Miss
cache.delete("user:1");             // Remove

// 5. Metrics
metrics.printMetrics();
```

---

## 📝 Whiteboard Template

```
1. Draw boxes: Cache, EvictionStrategy, CacheObserver
2. Show arrows: Cache → Strategy (composition)
3. Show arrows: Cache → Observer (list)
4. Label patterns: Strategy, Observer, Factory, Singleton
5. List operations: get, set, delete, expire, ttl
6. Mention SOLID: SRP, OCP, LSP, ISP, DIP
```

---

## 🎓 Final Checklist Before Interview

- [ ] Can explain SFOS in 30 seconds
- [ ] Can draw architecture diagram
- [ ] Can explain each SOLID principle with example
- [ ] Can code LRU eviction from scratch
- [ ] Can explain thread safety approach
- [ ] Can discuss scalability (distributed cache)
- [ ] Can run demo and explain output
- [ ] Can answer "why this pattern?" for each

---

## 🔥 Power Phrases

1. "**SFOS patterns** for flexibility and maintainability"
2. "**SOLID principles** ensure clean, extensible design"
3. "**O(1) operations** with thread-safe concurrent data structures"
4. "**Observer pattern** decouples monitoring from core logic"
5. "**Strategy pattern** enables runtime algorithm selection"
6. "**Production-ready** with background cleanup and metrics"

---

## 💡 Last-Minute Tips

1. **Start with SFOS** - Easy to remember, covers all patterns
2. **Use Redis terminology** - Shows real-world knowledge
3. **Mention thread safety** - Shows production thinking
4. **Draw the diagram** - Visual learners appreciate it
5. **Code one pattern live** - Proves you understand it
6. **Discuss trade-offs** - LRU vs LFU vs FIFO
7. **Extend the design** - Distributed, persistence, etc.

---

## 🎯 One-Liner Summary
"Redis-like cache with **SFOS patterns** + **SOLID principles** = Flexible, maintainable, production-ready system."

**Remember: Patterns solve problems, SOLID keeps it clean!** ✨
