# URL Shortener - Interview Guide

## Overview
A production-ready URL shortener system demonstrating SOLID principles and design patterns.

## Key Bugs Fixed
1. **HashBasedKeyGenerator**: Fixed `StringIndexOutOfBoundsException` when hash codes were negative or too short
2. **URL Validation**: Added proper validation to prevent null/empty URLs
3. **Error Handling**: Comprehensive exception handling for invalid inputs

## Design Patterns Implemented

### 1. Strategy Pattern (Key Generation)
- **Interface**: `KeyGenerator`
- **Implementations**: 
  - `HashBasedKeyGenerator` - Deterministic, hash-based
  - `RandomKeyGenerator` - Random 6-character keys
  - `Base62KeyGenerator` - Sequential counter-based (production-style)
- **Benefit**: Easy to add new key generation algorithms without modifying existing code

### 2. Factory Pattern
- **Class**: `KeyGeneratorFactory`
- **Purpose**: Centralized creation of key generators
- **Benefit**: Encapsulates object creation logic

### 3. Observer Pattern (Analytics)
- **Interface**: `AnalyticsObserver`
- **Implementation**: `AnalyticsService`
- **Purpose**: Track URL operations (shortening, expansion)
- **Benefit**: Decouples analytics from core business logic

### 4. Singleton Pattern
- **Class**: `UrlShortenerConfig`
- **Implementation**: Thread-safe double-checked locking
- **Purpose**: Centralized configuration management
- **Benefit**: Single source of truth for system settings

### 5. Repository Pattern
- **Interface**: `UrlRepository`
- **Implementation**: `InMemoryUrlRepository`
- **Benefit**: Data access abstraction, easy to swap with database implementation

## SOLID Principles

### Single Responsibility Principle (S)
- `UrlRepository` - Only handles data persistence
- `KeyGenerator` - Only generates keys
- `UrlValidator` - Only validates URLs
- `AnalyticsService` - Only tracks metrics

### Open/Closed Principle (O)
- System is open for extension (add new key generators, observers)
- Closed for modification (no need to change existing code)

### Liskov Substitution Principle (L)
- All `KeyGenerator` implementations are interchangeable
- Any `UrlRepository` implementation can replace another

### Interface Segregation Principle (I)
- Small, focused interfaces (4-5 methods max)
- Clients only depend on methods they use

### Dependency Inversion Principle (D)
- `UrlShortenerService` depends on abstractions (interfaces)
- Not coupled to concrete implementations

## Key Features

### 1. Collision Handling
```java
while (attempts < config.getMaxRetries()) {
    shortKey = keyGenerator.generateKey(longUrl);
    if (!repository.exists(shortKey)) break;
    attempts++;
}
```

### 2. URL Validation
- Checks for null/empty URLs
- Validates protocol (http/https)
- Extensible for more sophisticated validation

### 3. Analytics Tracking
- Tracks total shortened/expanded URLs
- Monitors most popular URLs
- Access count per URL
- Creation timestamps

### 4. Error Handling
- Invalid URL format
- Short URL not found
- Key generation failures

## Interview Talking Points

### Scalability Considerations
1. **Database**: Replace `InMemoryUrlRepository` with Redis/MySQL
2. **Distributed Key Generation**: Use distributed counter or UUID-based approach
3. **Caching**: Add cache layer for frequently accessed URLs
4. **Rate Limiting**: Prevent abuse with rate limiting per user/IP
5. **Custom Short URLs**: Allow users to specify custom short codes

### Time Complexity
- `shortenUrl()`: O(1) average, O(k) worst case (k = max retries)
- `expandUrl()`: O(1)
- `exists()`: O(1)

### Space Complexity
- O(n) where n = number of URLs stored

### Production Enhancements
1. **Expiration**: Add TTL for URLs
2. **Analytics Dashboard**: Real-time metrics
3. **Custom Domains**: Support multiple short domains
4. **QR Code Generation**: Generate QR codes for short URLs
5. **A/B Testing**: Track conversion rates
6. **Security**: Prevent malicious URLs, add authentication

## Sample Interview Questions & Answers

**Q: How would you handle 1 million requests per second?**
A: 
- Use distributed caching (Redis cluster)
- Implement read replicas for database
- Use CDN for static content
- Horizontal scaling with load balancers
- Pre-generate keys in batches

**Q: How do you ensure unique short URLs?**
A: 
- Check existence before saving (current implementation)
- Use distributed locks for concurrent requests
- Pre-allocate key ranges to different servers
- Use UUID-based generation for guaranteed uniqueness

**Q: What if the same long URL is shortened multiple times?**
A: Two approaches:
1. **Always create new**: Current implementation (better for analytics)
2. **Return existing**: Check if long URL exists, return existing short URL (saves space)

**Q: How would you implement custom short URLs?**
A: 
- Add validation to check if custom key is available
- Reserve certain patterns for system use
- Implement profanity filter
- Charge premium for custom URLs

## Code Walkthrough Tips

1. Start with interfaces - explain abstraction
2. Show Strategy Pattern with key generators
3. Demonstrate SOLID with dependency injection
4. Walk through collision handling logic
5. Show Observer Pattern with analytics
6. Demonstrate error handling
7. Run the test cases to show it works

## Time to Implement in Interview
- Basic version (no patterns): 15-20 minutes
- With design patterns: 30-40 minutes
- Full implementation with comments: 45-60 minutes
