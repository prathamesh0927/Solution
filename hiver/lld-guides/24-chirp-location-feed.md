# Design Chirp (Location-based Feed)

**Role:** SDE-2 | **Year:** Oct 2023 | **Source:** X (Early Hiver)

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Post chirp** with location and text
- **View nearby chirps** within radius
- **Like/comment** on chirps
- **Follow users**
- **Feed**: Show chirps from followed users + nearby
- **Search** chirps by location/hashtags

### Non-Functional Requirements
- Real-time feed updates
- Support 1M+ users
- Low latency (<100ms)
- Geospatial queries

### Assumptions
- Radius: 5km default
- Max chirp: 280 characters
- Location: GPS coordinates

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String username;
    String bio;
    Location currentLocation;
    Set<String> followingIds;
    Set<String> followerIds;
}

class Chirp {
    String id;
    String userId;
    String content;
    Location location;
    LocalDateTime createdAt;
    int likeCount;
    int commentCount;
    List<String> hashtags;
}

class Location {
    double latitude;
    double longitude;
    String placeName;
}

class Like {
    String chirpId;
    String userId;
    LocalDateTime likedAt;
}

class Comment {
    String id;
    String chirpId;
    String userId;
    String text;
    LocalDateTime createdAt;
}

class Follow {
    String followerId;
    String followingId;
    LocalDateTime followedAt;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ChirpService {
    Chirp postChirp(String userId, String content, Location location);
    List<Chirp> getNearbyChirps(Location location, double radiusKm);
    List<Chirp> getFeed(String userId, int page, int size);
    void likeChirp(String userId, String chirpId);
    Comment addComment(String userId, String chirpId, String text);
}

interface SocialService {
    void followUser(String followerId, String followingId);
    void unfollowUser(String followerId, String followingId);
    List<User> getFollowers(String userId);
    List<User> getFollowing(String userId);
}
```

### Flow: Post Chirp
1. Validate content (1-280 chars)
2. Extract hashtags (#trending)
3. Get user's current location
4. Create chirp with location
5. Index in geospatial database
6. Notify followers
7. Update user's feed

### Flow: Get Nearby Chirps
1. User's location: (lat, lng)
2. **Geospatial query**: Find chirps within 5km
3. Sort by distance or recency
4. Return paginated results

### Geospatial Query
```java
public List<Chirp> getNearbyChirps(Location location, double radiusKm) {
    // Using geohash or spatial index
    List<Chirp> chirps = chirpRepo.findWithinRadius(
        location.latitude,
        location.longitude,
        radiusKm
    );
    
    // Calculate distance and sort
    chirps.sort((c1, c2) -> {
        double dist1 = calculateDistance(location, c1.location);
        double dist2 = calculateDistance(location, c2.location);
        return Double.compare(dist1, dist2);
    });
    
    return chirps;
}

private double calculateDistance(Location loc1, Location loc2) {
    // Haversine formula
    double lat1 = Math.toRadians(loc1.latitude);
    double lat2 = Math.toRadians(loc2.latitude);
    double dLat = lat2 - lat1;
    double dLon = Math.toRadians(loc2.longitude - loc1.longitude);
    
    double a = Math.sin(dLat/2) * Math.sin(dLat/2) +
               Math.cos(lat1) * Math.cos(lat2) *
               Math.sin(dLon/2) * Math.sin(dLon/2);
    
    double c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return 6371 * c;  // Earth radius in km
}
```

### Flow: Generate Feed
```java
public List<Chirp> getFeed(String userId, int page, int size) {
    User user = userRepo.findById(userId);
    
    // Get chirps from followed users
    List<Chirp> followingChirps = chirpRepo.findByUserIds(
        user.followingIds,
        page,
        size
    );
    
    // Get nearby chirps
    List<Chirp> nearbyChirps = getNearbyChirps(user.currentLocation, 5.0);
    
    // Merge and rank
    List<Chirp> feed = mergeAndRank(followingChirps, nearbyChirps);
    
    return feed;
}

private List<Chirp> mergeAndRank(List<Chirp> following, List<Chirp> nearby) {
    // Scoring algorithm
    // Score = recency_score + engagement_score + proximity_score
    
    Map<String, Double> scores = new HashMap<>();
    
    for (Chirp chirp : following) {
        double score = calculateScore(chirp, true, false);
        scores.put(chirp.id, score);
    }
    
    for (Chirp chirp : nearby) {
        double score = calculateScore(chirp, false, true);
        scores.merge(chirp.id, score, Double::max);
    }
    
    // Sort by score
    List<Chirp> allChirps = new ArrayList<>();
    allChirps.addAll(following);
    allChirps.addAll(nearby);
    
    allChirps.sort((c1, c2) -> 
        Double.compare(scores.get(c2.id), scores.get(c1.id))
    );
    
    return allChirps;
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE chirps (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),
    content TEXT,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    place_name VARCHAR(255),
    created_at TIMESTAMP,
    like_count INT DEFAULT 0,
    comment_count INT DEFAULT 0,
    INDEX idx_user_time (user_id, created_at),
    SPATIAL INDEX idx_location (latitude, longitude)
);

CREATE TABLE follows (
    follower_id VARCHAR(36),
    following_id VARCHAR(36),
    followed_at TIMESTAMP,
    PRIMARY KEY (follower_id, following_id),
    INDEX idx_following (following_id)
);

CREATE TABLE likes (
    chirp_id VARCHAR(36),
    user_id VARCHAR(36),
    liked_at TIMESTAMP,
    PRIMARY KEY (chirp_id, user_id)
);

-- Nearby chirps (simplified, use spatial functions in production)
SELECT * FROM chirps
WHERE ABS(latitude - ?) < 0.05  -- ~5km
  AND ABS(longitude - ?) < 0.05
ORDER BY created_at DESC
LIMIT 50;

-- Feed: chirps from followed users
SELECT c.* FROM chirps c
JOIN follows f ON c.user_id = f.following_id
WHERE f.follower_id = ?
ORDER BY c.created_at DESC
LIMIT 20;

-- Trending chirps (most liked in last 24h)
SELECT * FROM chirps
WHERE created_at > NOW() - INTERVAL 24 HOUR
ORDER BY like_count DESC
LIMIT 10;

-- Search by hashtag
SELECT * FROM chirps
WHERE content LIKE '%#trending%'
ORDER BY created_at DESC;
```

---

## 5. Concurrency Handling

### Problem: Concurrent Likes
**Solution: Atomic Increment**
```sql
UPDATE chirps SET like_count = like_count + 1 WHERE id = ?;
```

```java
public void likeChirp(String userId, String chirpId) {
    // Check if already liked
    if (likeRepo.exists(chirpId, userId)) {
        return;  // Already liked
    }
    
    // Add like
    likeRepo.save(new Like(chirpId, userId));
    
    // Increment count
    chirpRepo.incrementLikeCount(chirpId);
}
```

### Problem: Feed Generation
**Solution: Async + Cache**
```java
@Async
public void generateFeed(String userId) {
    List<Chirp> feed = computeFeed(userId);
    cacheService.set("feed:" + userId, feed, 300);  // 5 min TTL
}
```

---

## 6. State & Validation Logic

### Validations
- Content: 1-280 chars
- Location: Valid coordinates
- User exists
- Not following self

### Edge Cases
- **No nearby chirps**: Show popular chirps
- **No followers**: Show nearby only
- **Location disabled**: Show global feed
- **Duplicate like**: Ignore
- **Delete chirp**: Cascade delete likes/comments

---

## 7. Improvements

1. **Geohashing**: Efficient spatial indexing
2. **Real-time Updates**: WebSocket for live feed
3. **Trending Hashtags**: Track popular tags
4. **Stories**: 24-hour ephemeral posts
5. **Push Notifications**: New chirps nearby
6. **Privacy**: Hide location, private account
7. **Moderation**: Report inappropriate content

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Geospatial queries: 12 min
- Feed generation: 12 min
- Concurrency: 8 min
- SQL: 10 min
- Improvements: 5 min

### Key Points
- **Geospatial indexing** (spatial index, geohash)
- **Feed ranking** (recency + engagement + proximity)
- **Haversine formula** for distance
- **Follow graph** (many-to-many)
- **Real-time updates** (WebSocket/polling)

### Common Mistakes
- Not using spatial index (slow queries)
- Missing feed ranking algorithm
- Forgetting to cache feeds
- Not handling location privacy
- Overcomplicating with too many features

### Geohashing
```
Location → Geohash → Prefix matching
(37.7749, -122.4194) → "9q8yy"
Nearby: All geohashes starting with "9q8"
```
