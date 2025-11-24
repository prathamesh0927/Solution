import java.util.*;

/**
 * URL SHORTENER - Interview LLD
 * Patterns: Strategy, Factory, Singleton, Repository
 * SOLID: All 5 principles demonstrated
 */

// ========== INTERFACES ==========

interface UrlRepository {
    void save(String key, String url);
    String get(String key);
    boolean exists(String key);
}

interface KeyGenerator {
    String generateKey(String url);
}

// ========== REPOSITORY ==========

class InMemoryUrlRepository implements UrlRepository {
    private final Map<String, String> storage = new HashMap<>();
    
    public void save(String key, String url) {
        storage.put(key, url);
    }
    
    public String get(String key) {
        return storage.get(key);
    }
    
    public boolean exists(String key) {
        return storage.containsKey(key);
    }
}

// ========== STRATEGY PATTERN - KEY GENERATORS ==========

// Hash-based: Deterministic, same URL = same key
class HashBasedKeyGenerator implements KeyGenerator {
    public String generateKey(String url) {
        int hash = Math.abs(url.hashCode());
        String hex = Integer.toHexString(hash);
        return hex.length() >= 6 ? hex.substring(0, 6) : String.format("%6s", hex).replace(' ', '0');
    }
}

// Random: Better collision resistance
class RandomKeyGenerator implements KeyGenerator {
    private static final String CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    private final Random random = new Random();
    
    public String generateKey(String url) {
        StringBuilder key = new StringBuilder(6);
        for (int i = 0; i < 6; i++) {
            key.append(CHARS.charAt(random.nextInt(CHARS.length())));
        }
        return key.toString();
    }
}

// Base62: Production-style sequential encoding
class Base62KeyGenerator implements KeyGenerator {
    private static final String BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    private long counter = 1000000;
    
    public synchronized String generateKey(String url) {
        long num = counter++;
        StringBuilder key = new StringBuilder();
        while (num > 0) {
            key.append(BASE62.charAt((int)(num % 62)));
            num /= 62;
        }
        return key.reverse().toString();
    }
}

// ========== FACTORY PATTERN ==========

class KeyGeneratorFactory {
    public static KeyGenerator create(String type) {
        switch (type.toLowerCase()) {
            case "hash": return new HashBasedKeyGenerator();
            case "random": return new RandomKeyGenerator();
            case "base62": return new Base62KeyGenerator();
            default: throw new IllegalArgumentException("Unknown type: " + type);
        }
    }
}

// ========== SINGLETON - CONFIGURATION ==========

class Config {
    private static volatile Config instance;
    private final String baseUrl = "https://short.ly/";
    private final int maxRetries = 5;
    
    private Config() {}
    
    public static Config getInstance() {
        if (instance == null) {
            synchronized (Config.class) {
                if (instance == null) instance = new Config();
            }
        }
        return instance;
    }
    
    public String getBaseUrl() { return baseUrl; }
    public int getMaxRetries() { return maxRetries; }
}

// ========== CORE SERVICE ==========

class UrlShortenerService {
    private final UrlRepository repository;
    private final KeyGenerator keyGenerator;
    private final Config config;
    
    public UrlShortenerService(UrlRepository repository, KeyGenerator keyGenerator) {
        this.repository = repository;
        this.keyGenerator = keyGenerator;
        this.config = Config.getInstance();
    }
    
    // Shorten URL with collision handling
    public String shortenUrl(String longUrl) {
        if (longUrl == null || !longUrl.startsWith("http")) {
            throw new IllegalArgumentException("Invalid URL");
        }
        
        String key = null;
        int attempts = 0;
        
        // Retry until unique key found
        while (attempts < config.getMaxRetries()) {
            key = keyGenerator.generateKey(longUrl);
            if (!repository.exists(key)) break;
            attempts++;
        }
        
        if (attempts >= config.getMaxRetries()) {
            throw new RuntimeException("Failed to generate unique key");
        }
        
        repository.save(key, longUrl);
        return config.getBaseUrl() + key;
    }
    
    // Expand short URL to original
    public String expandUrl(String shortUrl) {
        if (shortUrl == null || !shortUrl.startsWith(config.getBaseUrl())) {
            throw new IllegalArgumentException("Invalid short URL");
        }
        
        String key = shortUrl.substring(config.getBaseUrl().length());
        String longUrl = repository.get(key);
        
        if (longUrl == null) {
            throw new IllegalArgumentException("URL not found");
        }
        
        return longUrl;
    }
}

// ========== MAIN ==========

public class UrlShortener {
    public static void main(String[] args) {
        // Dependency Injection
        UrlRepository repo = new InMemoryUrlRepository();
        KeyGenerator generator = KeyGeneratorFactory.create("random");
        UrlShortenerService service = new UrlShortenerService(repo, generator);
        
        // Test 1: Basic flow
        System.out.println("=== Test 1: Basic Shortening ===");
        test(service, "https://example.com/product/12345");
        
        // Test 2: Another URL
        System.out.println("\n=== Test 2: Different URL ===");
        test(service, "https://github.com/trending");
        
        // Test 3: Multiple expansions
        System.out.println("\n=== Test 3: Multiple Expansions ===");
        String shortUrl = service.shortenUrl("https://openai.com/gpt");
        System.out.println("Short: " + shortUrl);
        for (int i = 1; i <= 3; i++) {
            System.out.println("Expand " + i + ": " + service.expandUrl(shortUrl));
        }
        
        // Test 4: Error handling
        System.out.println("\n=== Test 4: Error Handling ===");
        try {
            service.shortenUrl("invalid-url");
        } catch (Exception e) {
            System.out.println("✓ Caught: " + e.getMessage());
        }
        
        try {
            service.expandUrl("https://short.ly/XXXXXX");
        } catch (Exception e) {
            System.out.println("✓ Caught: " + e.getMessage());
        }
        
        // Test 5: Different generators
        System.out.println("\n=== Test 5: Hash Generator ===");
        KeyGenerator hashGen = KeyGeneratorFactory.create("hash");
        UrlShortenerService hashService = new UrlShortenerService(new InMemoryUrlRepository(), hashGen);
        test(hashService, "https://example.com/same-url");
        test(hashService, "https://example.com/same-url"); // Same key for same URL
    }
    
    private static void test(UrlShortenerService service, String url) {
        String shortened = service.shortenUrl(url);
        String expanded = service.expandUrl(shortened);
        System.out.println("Original : " + url);
        System.out.println("Shortened: " + shortened);
        System.out.println("Expanded : " + expanded);
        System.out.println("Match    : " + url.equals(expanded));
    }
}
