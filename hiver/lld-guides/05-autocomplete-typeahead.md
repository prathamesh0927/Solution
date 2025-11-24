# Design Autocomplete / Typeahead Suggestion

**Role:** SDE-2 | **Year:** May 2025 | **Source:** X

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Suggest** top-k completions as user types
- **Real-time** suggestions (<100ms latency)
- **Ranking** by popularity/relevance
- **Support** prefix matching
- **Update** suggestions based on user searches

### Non-Functional Requirements
- Low latency (<100ms)
- Handle 10,000 queries/sec
- Support 10M+ search terms
- Case-insensitive matching

### Assumptions
- Return top 10 suggestions
- Prefix length: min 2 characters
- English language only (initially)
- Popularity based on search frequency

---

## 2. Entities & Data Models

```java
class SearchTerm {
    String id;
    String term;
    long frequency;      // Search count
    double score;        // Ranking score
    LocalDateTime lastUpdated;
}

class TrieNode {
    Map<Character, TrieNode> children;
    boolean isEndOfWord;
    String term;         // Store complete term at leaf
    long frequency;      // For ranking
    List<String> topSuggestions;  // Pre-computed top-k
}

class UserSearch {
    String userId;
    String query;
    String selectedSuggestion;
    LocalDateTime timestamp;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface AutocompleteService {
    List<String> getSuggestions(String prefix, int limit);
    void recordSearch(String userId, String query, String selected);
    void updateFrequency(String term);
}
```

### Flow: Get Suggestions
1. Validate prefix (min 2 chars)
2. Normalize: lowercase, trim
3. Lookup in Trie
   - Traverse to prefix node
   - Return pre-computed top-k suggestions
4. If cache miss: Query database
5. Return suggestions sorted by frequency

### Flow: Record Search
1. User types "java spring"
2. User selects "java spring boot tutorial"
3. Increment frequency for selected term
4. Async: Update Trie with new frequency
5. Async: Log search for analytics

### Data Structure: Trie (Prefix Tree)
```
         root
        /    \
       j      p
       |      |
       a      y
       |      |
       v      t
       |      |
       a      h
      / \     |
     [java]   o
      |       |
      s       n
      |      [python]
      p
      |
      r
      |
      i
      |
      n
      |
      g
     [java spring]
```

Each node stores:
- Character
- Children map
- Is end of word
- Top-10 suggestions (pre-computed)

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE search_terms (
    id VARCHAR(36) PRIMARY KEY,
    term VARCHAR(255) UNIQUE NOT NULL,
    frequency BIGINT DEFAULT 0,
    score DOUBLE DEFAULT 0,
    last_updated TIMESTAMP,
    INDEX idx_term (term),
    INDEX idx_frequency (frequency DESC)
);

CREATE TABLE user_searches (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(36),
    query VARCHAR(255),
    selected_suggestion VARCHAR(255),
    timestamp TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_id (user_id),
    INDEX idx_timestamp (timestamp)
);

-- Get top suggestions by prefix (fallback if Trie miss)
SELECT term, frequency 
FROM search_terms 
WHERE term LIKE 'java%' 
ORDER BY frequency DESC 
LIMIT 10;

-- Update frequency
UPDATE search_terms 
SET frequency = frequency + 1, last_updated = NOW() 
WHERE term = ?;

-- Insert new term
INSERT INTO search_terms (term, frequency) 
VALUES (?, 1) 
ON DUPLICATE KEY UPDATE frequency = frequency + 1;

-- Get trending searches (last 24 hours)
SELECT query, COUNT(*) as count
FROM user_searches
WHERE timestamp > NOW() - INTERVAL 24 HOUR
GROUP BY query
ORDER BY count DESC
LIMIT 20;

-- Get user search history
SELECT query, selected_suggestion, timestamp
FROM user_searches
WHERE user_id = ?
ORDER BY timestamp DESC
LIMIT 50;
```

---

## 5. Concurrency Handling

### Problem 1: Concurrent Frequency Updates
**Scenario**: Multiple users search "java" simultaneously

#### Solution: Atomic Increment (Database)
```sql
UPDATE search_terms SET frequency = frequency + 1 WHERE term = ?;
```

#### Solution: Redis Counter
```java
public void recordSearch(String term) {
    // Atomic increment in Redis
    long newFreq = redisTemplate.opsForValue().increment("term:freq:" + term);
    
    // Async sync to DB (batch)
    if (newFreq % 100 == 0) {
        asyncUpdateDatabase(term, newFreq);
    }
}
```

### Problem 2: Trie Updates During Reads
**Scenario**: Rebuilding Trie while serving suggestions

#### Solution: Read-Write Lock
```java
class TrieService {
    private TrieNode root;
    private ReadWriteLock lock = new ReentrantReadWriteLock();
    
    public List<String> getSuggestions(String prefix) {
        lock.readLock().lock();
        try {
            return searchTrie(root, prefix);
        } finally {
            lock.readLock().unlock();
        }
    }
    
    public void rebuildTrie() {
        TrieNode newRoot = buildNewTrie();
        
        lock.writeLock().lock();
        try {
            this.root = newRoot;  // Atomic swap
        } finally {
            lock.writeLock().unlock();
        }
    }
}
```

#### Solution: Double Buffering
```java
class TrieService {
    private volatile TrieNode activeRoot;
    private TrieNode inactiveRoot;
    
    public List<String> getSuggestions(String prefix) {
        return searchTrie(activeRoot, prefix);  // No lock needed
    }
    
    public void rebuildTrie() {
        inactiveRoot = buildNewTrie();
        activeRoot = inactiveRoot;  // Atomic swap (volatile)
    }
}
```

### Problem 3: Cache Invalidation
**Scenario**: Frequency updated, cache stale

#### Solution: TTL-based Cache
```java
@Cacheable(value = "suggestions", key = "#prefix", ttl = 300)
public List<String> getSuggestions(String prefix) {
    return trieService.search(prefix);
}

// On frequency update
@CacheEvict(value = "suggestions", allEntries = true)
public void updateFrequency(String term) {
    // Update logic
}
```

---

## 6. State & Validation Logic

### Search Term States
```
NEW → ACTIVE (first search)
ACTIVE → TRENDING (high frequency spike)
ACTIVE → STALE (no searches in 90 days)
```

### Validations
1. **Get Suggestions**
   - Prefix: 2-50 chars
   - Alphanumeric + spaces only
   - Limit: 1-20

2. **Record Search**
   - Query not empty
   - Selected suggestion from returned list

### Edge Cases
- **Empty prefix**: Return trending searches
- **No matches**: Return popular searches or empty
- **Special characters**: Strip or escape
- **Very long prefix**: Truncate to 50 chars
- **Case sensitivity**: Normalize to lowercase
- **Typos**: Implement fuzzy matching (optional)
- **Offensive terms**: Blacklist filter

---

## 7. Improvements

### After Core Flow

1. **Personalized Suggestions**
   - User search history
   - Location-based suggestions
   - Collaborative filtering

2. **Fuzzy Matching**
   - Edit distance (Levenshtein)
   - Handle typos: "jaav" → "java"
   - Phonetic matching (Soundex)

3. **Multi-language Support**
   - Separate Trie per language
   - Unicode normalization
   - Language detection

4. **Contextual Ranking**
   - Time decay: Recent searches rank higher
   - Trending boost: Viral terms
   - Personalization: User's past clicks

5. **Distributed Trie**
   - Partition by prefix: a-m on Server1, n-z on Server2
   - Replicate for availability
   - Consistent hashing

6. **Real-time Updates**
   - Stream processing (Kafka)
   - Incremental Trie updates
   - Avoid full rebuilds

7. **Analytics**
   - Click-through rate (CTR)
   - Position of selected suggestion
   - A/B testing different ranking algorithms

8. **Caching Strategy**
   - Cache hot prefixes (Redis)
   - LRU eviction
   - Pre-compute top-1000 queries

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Trie explanation: 10 min
- APIs + Flows: 10 min
- Concurrency: 12 min
- SQL: 8 min
- Edge cases: 8 min
- Improvements: 7 min

### Key Points to Emphasize
- **Trie** for O(k) prefix search (k = prefix length)
- **Pre-computed top-k** at each node (space-time tradeoff)
- **Frequency-based ranking** (simple and effective)
- **Caching** for hot prefixes
- **Async frequency updates** (don't block suggestions)

### Common Mistakes
- Not using Trie (using SQL LIKE is too slow)
- Forgetting to normalize input (case, trim)
- Not handling concurrent frequency updates
- Missing cache invalidation strategy
- Overcomplicating ranking algorithm

### Trie Complexity
- **Insert**: O(m) where m = term length
- **Search**: O(k) where k = prefix length
- **Space**: O(ALPHABET_SIZE * N * M) where N = terms, M = avg length
- **Optimization**: Store only top-k at each node

### Alternative: Inverted Index
If Trie too memory-intensive:
```
Prefix → Term IDs
"ja" → [1, 5, 12, 45, ...]
"jav" → [1, 5, 12, ...]
"java" → [1, 5, 12]

Term ID → (Term, Frequency)
1 → ("java", 1000000)
5 → ("javascript", 800000)
```
