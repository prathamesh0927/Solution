package prep.LLD.cache;

import java.util.*;
import java.util.concurrent.*;
import java.time.LocalDateTime;
import java.time.Duration;

// ==================== EVICTION STRATEGIES (Strategy Pattern) ====================
interface EvictionStrategy {
    void recordAccess(String key);
    String evict();
    void remove(String key);
}

// LRU - Least Recently Used
class LRUEvictionStrategy implements EvictionStrategy {
    private final LinkedHashMap<String, Boolean> accessOrder;
    
    public LRUEvictionStrategy() {
        this.accessOrder = new LinkedHashMap<>(16, 0.75f, true);
    }
    
    @Override
    public void recordAccess(String key) {
        accessOrder.put(key, true);
    }
    
    @Override
    public String evict() {
        if (accessOrder.isEmpty()) return null;
        String key = accessOrder.keySet().iterator().next();
        accessOrder.remove(key);
        return key;
    }
    
    @Override
    public void remove(String key) {
        accessOrder.remove(key);
    }
}

// LFU - Least Frequently Used
class LFUEvictionStrategy implements EvictionStrategy {
    private final Map<String, Integer> frequency;
    
    public LFUEvictionStrategy() {
        this.frequency = new ConcurrentHashMap<>();
    }
    
    @Override
    public void recordAccess(String key) {
        frequency.merge(key, 1, Integer::sum);
    }
    
    @Override
    public String evict() {
        if (frequency.isEmpty()) return null;
        String leastFrequent = frequency.entrySet().stream()
            .min(Map.Entry.comparingByValue())
            .map(Map.Entry::getKey)
            .orElse(null);
        if (leastFrequent != null) {
            frequency.remove(leastFrequent);
        }
        return leastFrequent;
    }
    
    @Override
    public void remove(String key) {
        frequency.remove(key);
    }
}

// FIFO - First In First Out
class FIFOEvictionStrategy implements EvictionStrategy {
    private final Queue<String> queue;
    
    public FIFOEvictionStrategy() {
        this.queue = new LinkedList<>();
    }
    
    @Override
    public void recordAccess(String key) {
        if (!queue.contains(key)) {
            queue.offer(key);
        }
    }
    
    @Override
    public String evict() {
        return queue.poll();
    }
    
    @Override
    public void remove(String key) {
        queue.remove(key);
    }
}

// ==================== CACHE ENTRY ====================
class CacheEntry<V> {
    private V value;
    private LocalDateTime expiryTime;
    
    public CacheEntry(V value, Long ttlSeconds) {
        this.value = value;
        if (ttlSeconds != null && ttlSeconds > 0) {
            this.expiryTime = LocalDateTime.now().plusSeconds(ttlSeconds);
        }
    }
    
    public boolean isExpired() {
        return expiryTime != null && LocalDateTime.now().isAfter(expiryTime);
    }
    
    public V getValue() { return value; }
    public void setValue(V value) { this.value = value; }
    public LocalDateTime getExpiryTime() { return expiryTime; }
    public void setExpiryTime(LocalDateTime expiryTime) { this.expiryTime = expiryTime; }
}

// ==================== OBSERVER PATTERN ====================
interface CacheObserver {
    void onCacheEvent(CacheEvent event);
}

class CacheEvent {
    enum EventType { SET, GET, DELETE, EVICT, EXPIRE, HIT, MISS }
    
    private final EventType type;
    private final String key;
    private final Object value;
    private final LocalDateTime timestamp;
    
    public CacheEvent(EventType type, String key, Object value) {
        this.type = type;
        this.key = key;
        this.value = value;
        this.timestamp = LocalDateTime.now();
    }
    
    public EventType getType() { return type; }
    public String getKey() { return key; }
    public Object getValue() { return value; }
    public LocalDateTime getTimestamp() { return timestamp; }
}

// Logging Observer
class LoggingObserver implements CacheObserver {
    @Override
    public void onCacheEvent(CacheEvent event) {
        System.out.printf("[LOG] %s - %s: key=%s at %s%n", 
            event.getType(), 
            event.getType() == CacheEvent.EventType.HIT ? "Cache Hit" : 
            event.getType() == CacheEvent.EventType.MISS ? "Cache Miss" : "Event",
            event.getKey(), 
            event.getTimestamp());
    }
}

// Metrics Observer
class MetricsObserver implements CacheObserver {
    private int hits = 0;
    private int misses = 0;
    private int evictions = 0;
    private int expirations = 0;
    
    @Override
    public void onCacheEvent(CacheEvent event) {
        switch (event.getType()) {
            case HIT: hits++; break;
            case MISS: misses++; break;
            case EVICT: evictions++; break;
            case EXPIRE: expirations++; break;
            case SET:
            case GET:
            case DELETE:
            default:
                // No metrics tracking for these events
                break;
        }
    }
    
    public void printMetrics() {
        int total = hits + misses;
        double hitRate = total > 0 ? (hits * 100.0 / total) : 0;
        System.out.println("\n=== Cache Metrics ===");
        System.out.printf("Hits: %d%n", hits);
        System.out.printf("Misses: %d%n", misses);
        System.out.printf("Hit Rate: %.2f%%%n", hitRate);
        System.out.printf("Evictions: %d%n", evictions);
        System.out.printf("Expirations: %d%n", expirations);
    }
}

// ==================== SINGLETON CONFIG ====================
class CacheConfig {
    private static CacheConfig instance;
    private int maxSize = 100;
    private long defaultTTL = 300; // 5 minutes
    private boolean enableMetrics = true;
    private boolean enableLogging = true;
    
    private CacheConfig() {}
    
    public static synchronized CacheConfig getInstance() {
        if (instance == null) {
            instance = new CacheConfig();
        }
        return instance;
    }
    
    // Getters and Setters
    public int getMaxSize() { return maxSize; }
    public void setMaxSize(int maxSize) { this.maxSize = maxSize; }
    public long getDefaultTTL() { return defaultTTL; }
    public void setDefaultTTL(long defaultTTL) { this.defaultTTL = defaultTTL; }
    public boolean isEnableMetrics() { return enableMetrics; }
    public void setEnableMetrics(boolean enableMetrics) { this.enableMetrics = enableMetrics; }
    public boolean isEnableLogging() { return enableLogging; }
    public void setEnableLogging(boolean enableLogging) { this.enableLogging = enableLogging; }
}

// ==================== FACTORY PATTERN ====================
class CacheFactory {
    public static <V> Cache<V> createCache(String type, int maxSize) {
        EvictionStrategy strategy;
        switch (type.toUpperCase()) {
            case "LRU":
                strategy = new LRUEvictionStrategy();
                break;
            case "LFU":
                strategy = new LFUEvictionStrategy();
                break;
            case "FIFO":
                strategy = new FIFOEvictionStrategy();
                break;
            default:
                strategy = new LRUEvictionStrategy();
        }
        return new Cache<>(maxSize, strategy);
    }
}

// ==================== MAIN CACHE CLASS ====================
public class Cache<V> {
    private final Map<String, CacheEntry<V>> store;
    private final int maxSize;
    private final EvictionStrategy evictionStrategy;
    private final List<CacheObserver> observers;
    private final ScheduledExecutorService cleanupExecutor;
    
    // Constructor with Strategy injection (Dependency Inversion)
    public Cache(int maxSize, EvictionStrategy evictionStrategy) {
        this.maxSize = maxSize;
        this.store = new ConcurrentHashMap<>();
        this.evictionStrategy = evictionStrategy;
        this.observers = new CopyOnWriteArrayList<>();
        this.cleanupExecutor = Executors.newSingleThreadScheduledExecutor();
        
        // Start cleanup task for expired entries
        startCleanupTask();
    }
    
    // Observer management
    public void addObserver(CacheObserver observer) {
        observers.add(observer);
    }
    
    public void removeObserver(CacheObserver observer) {
        observers.remove(observer);
    }
    
    private void notifyObservers(CacheEvent event) {
        for (CacheObserver observer : observers) {
            observer.onCacheEvent(event);
        }
    }
    
    // Core Redis-like operations
    public void set(String key, V value) {
        set(key, value, null);
    }
    
    public void set(String key, V value, Long ttlSeconds) {
        if (key == null) throw new IllegalArgumentException("Key cannot be null");
        
        // Evict if at capacity and key doesn't exist
        if (store.size() >= maxSize && !store.containsKey(key)) {
            String evictKey = evictionStrategy.evict();
            if (evictKey != null) {
                store.remove(evictKey);
                notifyObservers(new CacheEvent(CacheEvent.EventType.EVICT, evictKey, null));
            }
        }
        
        CacheEntry<V> entry = new CacheEntry<>(value, ttlSeconds);
        store.put(key, entry);
        evictionStrategy.recordAccess(key);
        notifyObservers(new CacheEvent(CacheEvent.EventType.SET, key, value));
    }
    
    public V get(String key) {
        if (key == null) return null;
        
        CacheEntry<V> entry = store.get(key);
        if (entry == null) {
            notifyObservers(new CacheEvent(CacheEvent.EventType.MISS, key, null));
            return null;
        }
        
        if (entry.isExpired()) {
            delete(key);
            notifyObservers(new CacheEvent(CacheEvent.EventType.EXPIRE, key, null));
            notifyObservers(new CacheEvent(CacheEvent.EventType.MISS, key, null));
            return null;
        }
        
        evictionStrategy.recordAccess(key);
        notifyObservers(new CacheEvent(CacheEvent.EventType.HIT, key, entry.getValue()));
        return entry.getValue();
    }
    
    public boolean delete(String key) {
        if (key == null) return false;
        
        CacheEntry<V> removed = store.remove(key);
        if (removed != null) {
            evictionStrategy.remove(key);
            notifyObservers(new CacheEvent(CacheEvent.EventType.DELETE, key, null));
            return true;
        }
        return false;
    }
    
    public boolean exists(String key) {
        CacheEntry<V> entry = store.get(key);
        return entry != null && !entry.isExpired();
    }
    
    public void clear() {
        store.clear();
    }
    
    public int size() {
        return store.size();
    }
    
    public Set<String> keys() {
        return new HashSet<>(store.keySet());
    }
    
    // TTL operations
    public void expire(String key, long seconds) {
        CacheEntry<V> entry = store.get(key);
        if (entry != null) {
            entry.setExpiryTime(LocalDateTime.now().plusSeconds(seconds));
        }
    }
    
    public Long ttl(String key) {
        CacheEntry<V> entry = store.get(key);
        if (entry == null || entry.getExpiryTime() == null) return null;
        
        Duration duration = Duration.between(LocalDateTime.now(), entry.getExpiryTime());
        return duration.getSeconds();
    }
    
    // Cleanup task for expired entries
    private void startCleanupTask() {
        cleanupExecutor.scheduleAtFixedRate(() -> {
            List<String> expiredKeys = new ArrayList<>();
            for (Map.Entry<String, CacheEntry<V>> entry : store.entrySet()) {
                if (entry.getValue().isExpired()) {
                    expiredKeys.add(entry.getKey());
                }
            }
            for (String key : expiredKeys) {
                delete(key);
                notifyObservers(new CacheEvent(CacheEvent.EventType.EXPIRE, key, null));
            }
        }, 1, 1, TimeUnit.SECONDS);
    }
    
    public void shutdown() {
        cleanupExecutor.shutdown();
    }
    
    // ==================== DEMONSTRATION ====================
    public static void main(String[] args) throws InterruptedException {
        System.out.println("=== Redis-like Cache System Demo ===\n");
        
        // Configure cache using Singleton
        CacheConfig config = CacheConfig.getInstance();
        config.setMaxSize(5);
        config.setDefaultTTL(10);
        
        // Create cache using Factory
        Cache<String> cache = CacheFactory.createCache("LRU", config.getMaxSize());
        
        // Add observers
        MetricsObserver metrics = new MetricsObserver();
        cache.addObserver(new LoggingObserver());
        cache.addObserver(metrics);
        
        System.out.println("1. Basic SET/GET operations:");
        cache.set("user:1", "Alice");
        cache.set("user:2", "Bob");
        cache.set("user:3", "Charlie");
        System.out.println("GET user:1 = " + cache.get("user:1"));
        System.out.println("GET user:2 = " + cache.get("user:2"));
        System.out.println("GET user:999 = " + cache.get("user:999")); // Miss
        
        System.out.println("\n2. TTL operations:");
        cache.set("session:abc", "session_data", 3L); // 3 seconds TTL
        System.out.println("GET session:abc = " + cache.get("session:abc"));
        System.out.println("TTL session:abc = " + cache.ttl("session:abc") + " seconds");
        Thread.sleep(4000); // Wait for expiry
        System.out.println("GET session:abc (after expiry) = " + cache.get("session:abc"));
        
        System.out.println("\n3. Eviction (LRU) - max size is 5:");
        cache.set("key1", "value1");
        cache.set("key2", "value2");
        cache.set("key3", "value3");
        cache.set("key4", "value4");
        cache.set("key5", "value5");
        System.out.println("Cache size: " + cache.size());
        cache.set("key6", "value6"); // Should evict least recently used
        System.out.println("Cache size after adding 6th: " + cache.size());
        
        System.out.println("\n4. EXISTS and DELETE:");
        System.out.println("EXISTS key1 = " + cache.exists("key1"));
        cache.delete("key2");
        System.out.println("EXISTS key2 (after delete) = " + cache.exists("key2"));
        
        System.out.println("\n5. KEYS operation:");
        System.out.println("All keys: " + cache.keys());
        
        // Print metrics
        metrics.printMetrics();
        
        // Test different eviction strategies
        System.out.println("\n\n=== Testing LFU Strategy ===");
        Cache<String> lfuCache = CacheFactory.createCache("LFU", 3);
        lfuCache.addObserver(new LoggingObserver());
        
        lfuCache.set("a", "1");
        lfuCache.set("b", "2");
        lfuCache.set("c", "3");
        lfuCache.get("a"); // Access 'a' twice
        lfuCache.get("a");
        lfuCache.get("b"); // Access 'b' once
        lfuCache.set("d", "4"); // Should evict 'c' (least frequent)
        System.out.println("After LFU eviction - EXISTS c = " + lfuCache.exists("c"));
        System.out.println("After LFU eviction - EXISTS a = " + lfuCache.exists("a"));
        
        System.out.println("\n\n=== Testing FIFO Strategy ===");
        Cache<String> fifoCache = CacheFactory.createCache("FIFO", 3);
        fifoCache.addObserver(new LoggingObserver());
        
        fifoCache.set("x", "1");
        fifoCache.set("y", "2");
        fifoCache.set("z", "3");
        fifoCache.set("w", "4"); // Should evict 'x' (first in)
        System.out.println("After FIFO eviction - EXISTS x = " + fifoCache.exists("x"));
        System.out.println("After FIFO eviction - EXISTS y = " + fifoCache.exists("y"));
        
        // Cleanup
        cache.shutdown();
        lfuCache.shutdown();
        fifoCache.shutdown();
        
        System.out.println("\n=== Demo Complete ===");
    }
}
