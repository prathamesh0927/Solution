package prep.LLD.cache;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

// ==================== STRATEGY PATTERN: Eviction Policies ====================
interface EvictionStrategy {
    void recordAccess(String key);
    String evict();
    void remove(String key);
}

class LRUEviction implements EvictionStrategy {
    private final LinkedHashMap<String, Boolean> order = new LinkedHashMap<>(16, 0.75f, true);
    
    public void recordAccess(String key) { order.put(key, true); }
    public String evict() { 
        String key = order.keySet().iterator().next();
        order.remove(key);
        return key;
    }
    public void remove(String key) { order.remove(key); }
}

class LFUEviction implements EvictionStrategy {
    private final Map<String, Integer> freq = new HashMap<>();
    
    public void recordAccess(String key) { freq.merge(key, 1, Integer::sum); }
    public String evict() {
        String key = freq.entrySet().stream().min(Map.Entry.comparingByValue())
            .map(Map.Entry::getKey).orElse(null);
        freq.remove(key);
        return key;
    }
    public void remove(String key) { freq.remove(key); }
}

// ==================== OBSERVER PATTERN: Metrics ====================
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

// ==================== FACTORY PATTERN ====================
class CacheFactory {
    public static <V> CacheInterview<V> create(String type, int size) {
        EvictionStrategy strategy = "LFU".equals(type) ? new LFUEviction() : new LRUEviction();
        return new CacheInterview<>(size, strategy);
    }
}

// ==================== MAIN CACHE CLASS ====================
class CacheInterview<V> {
    private final Map<String, V> store = new ConcurrentHashMap<>();
    private final int maxSize;
    private final EvictionStrategy eviction;
    private final List<CacheObserver> observers = new ArrayList<>();
    
    public CacheInterview(int maxSize, EvictionStrategy eviction) {
        this.maxSize = maxSize;
        this.eviction = eviction;
    }
    
    public void addObserver(CacheObserver observer) { observers.add(observer); }
    
    private void notify(String event, String key) {
        for (CacheObserver obs : observers) obs.onEvent(event, key);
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
            notify("HIT", key);
        } else {
            notify("MISS", key);
        }
        return value;
    }
    
    public void delete(String key) {
        store.remove(key);
        eviction.remove(key);
    }
    
    // ==================== DEMO ====================
    public static void main(String[] args) {
        // Factory creates cache with LRU strategy
        CacheInterview<String> cache = CacheFactory.create("LRU", 3);
        
        // Observer tracks metrics
        MetricsObserver metrics = new MetricsObserver();
        cache.addObserver(metrics);
        
        // Basic operations
        cache.set("a", "1");
        cache.set("b", "2");
        cache.set("c", "3");
        System.out.println("GET a: " + cache.get("a")); // Hit
        System.out.println("GET x: " + cache.get("x")); // Miss
        
        cache.set("d", "4"); // Evicts 'b' (LRU)
        System.out.println("GET b: " + cache.get("b")); // Miss (evicted)
        
        metrics.printMetrics();
        
        // Test LFU
        System.out.println("\n=== LFU Test ===");
        CacheInterview<String> lfuCache = CacheFactory.create("LFU", 3);
        lfuCache.set("x", "1");
        lfuCache.set("y", "2");
        lfuCache.set("z", "3");
        lfuCache.get("x"); // x accessed 2 times
        lfuCache.get("x");
        lfuCache.set("w", "4"); // Evicts 'y' or 'z' (least frequent)
    }
}

/*
INTERVIEW TALKING POINTS (2 min):

1. DESIGN PATTERNS (SFOS):
   - Strategy: Swap LRU/LFU eviction algorithms
   - Factory: CacheFactory.create() encapsulates creation
   - Observer: MetricsObserver tracks hits/misses
   - (Singleton omitted for time - can add if asked)

2. SOLID PRINCIPLES:
   - SRP: Cache, EvictionStrategy, Observer separate concerns
   - OCP: Add new strategies without modifying Cache
   - LSP: Any EvictionStrategy works
   - ISP: Slim interfaces (3 methods each)
   - DIP: Cache depends on EvictionStrategy interface

3. KEY FEATURES:
   - O(1) get/set with ConcurrentHashMap
   - LRU: LinkedHashMap with access order
   - LFU: Frequency counter with stream min
   - Thread-safe for concurrent access
   - Extensible via patterns

4. TRADE-OFFS:
   - LRU: O(1) evict, good for temporal locality
   - LFU: O(n) evict, good for hot data
   - Removed TTL/cleanup for interview time constraints
   - Can add if time permits

WHAT TO CODE LIVE (10-15 min):
1. EvictionStrategy interface (2 min)
2. LRUEviction with LinkedHashMap (3 min)
3. Cache class with set/get (5 min)
4. Factory pattern (2 min)
5. Observer if time (3 min)

WHAT TO EXPLAIN VERBALLY:
- "I'd add TTL with expiry timestamps"
- "Background cleanup with ScheduledExecutor"
- "Distributed cache with consistent hashing"
- "Persistence with write-ahead log"
*/
