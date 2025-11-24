# Design Pastebin (Paste.ly)

**Role:** SDE-2 | **Year:** Feb 2024 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Create paste** with text content
- **Access paste** via unique URL
- **Expiration**: Auto-delete after time
- **Privacy**: Public, unlisted, private
- **Syntax highlighting** for code
- **Custom URL** (optional)

### Non-Functional Requirements
- Handle 1M pastes/day
- Low latency (<100ms)
- High availability

### Assumptions
- Max paste size: 1MB
- Default expiry: Never
- URL: 7-character short code

---

## 2. Entities & Data Models

```java
class Paste {
    String id;
    String shortCode;
    String content;
    String title;
    String userId;  // null for anonymous
    PastePrivacy privacy;
    String language;  // For syntax highlighting
    LocalDateTime createdAt;
    LocalDateTime expiresAt;
    int viewCount;
}

enum PastePrivacy { PUBLIC, UNLISTED, PRIVATE }

class User {
    String id;
    String email;
    int pasteCount;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface PasteService {
    String createPaste(String content, String title, PastePrivacy privacy, int expiryHours);
    Paste getPaste(String shortCode);
    boolean deletePaste(String shortCode, String userId);
}
```

### Flow: Create Paste
1. Validate content size (<1MB)
2. Generate unique short code (7 chars)
3. Store content (DB or S3)
4. Calculate expiry time
5. Return URL: `pastebin.com/{shortCode}`

### Flow: Access Paste
1. Lookup short code
2. Check expiry
3. Check privacy (if private, verify user)
4. Increment view count
5. Return content with syntax highlighting

### Short Code Generation
```java
public String generateShortCode() {
    String chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    StringBuilder code = new StringBuilder();
    Random random = new Random();
    
    for (int i = 0; i < 7; i++) {
        code.append(chars.charAt(random.nextInt(chars.length())));
    }
    
    // Check uniqueness
    if (pasteRepo.existsByShortCode(code.toString())) {
        return generateShortCode();  // Retry
    }
    
    return code.toString();
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE pastes (
    id VARCHAR(36) PRIMARY KEY,
    short_code VARCHAR(10) UNIQUE NOT NULL,
    content TEXT,
    title VARCHAR(255),
    user_id VARCHAR(36),
    privacy ENUM('PUBLIC', 'UNLISTED', 'PRIVATE'),
    language VARCHAR(50),
    created_at TIMESTAMP,
    expires_at TIMESTAMP,
    view_count INT DEFAULT 0,
    INDEX idx_short_code (short_code),
    INDEX idx_user (user_id, created_at),
    INDEX idx_expires (expires_at)
);

-- Get paste
SELECT * FROM pastes
WHERE short_code = ? AND (expires_at IS NULL OR expires_at > NOW());

-- User's pastes
SELECT short_code, title, created_at, view_count
FROM pastes
WHERE user_id = ?
ORDER BY created_at DESC;

-- Cleanup expired
DELETE FROM pastes WHERE expires_at < NOW();

-- Popular pastes
SELECT short_code, title, view_count
FROM pastes
WHERE privacy = 'PUBLIC'
ORDER BY view_count DESC
LIMIT 10;
```

---

## 5. Concurrency Handling

### Problem: Duplicate Short Codes
**Solution: Unique Constraint + Retry**
```sql
CREATE UNIQUE INDEX idx_short_code ON pastes(short_code);
```

```java
int retries = 3;
while (retries > 0) {
    String code = generateShortCode();
    try {
        pasteRepo.save(new Paste(code, content));
        return code;
    } catch (DuplicateKeyException e) {
        retries--;
    }
}
```

### Problem: View Count Race
**Solution: Atomic Increment**
```sql
UPDATE pastes SET view_count = view_count + 1 WHERE short_code = ?;
```

---

## 6. State & Validation Logic

### Paste States
```
NULL → ACTIVE (created)
ACTIVE → EXPIRED (expiry reached)
ACTIVE → DELETED (user deletes)
```

### Validations
- Content: 1-1MB
- Short code: 7 chars, alphanumeric
- Expiry: Future time or null

### Edge Cases
- **Expired paste**: Return 404
- **Private paste**: Check ownership
- **Large content**: Store in S3, DB has reference
- **Custom URL**: Check availability

---

## 7. Improvements

1. **Diff View**: Compare paste versions
2. **Embed**: Iframe for embedding
3. **API Access**: RESTful API
4. **Clone**: Duplicate paste
5. **Password Protection**: Encrypted pastes
6. **Rate Limiting**: Prevent spam

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 5 min
- Short code generation: 10 min
- APIs: 10 min
- Concurrency: 10 min
- SQL: 10 min
- Improvements: 10 min

### Key Points
- **Short code generation** (random + unique check)
- **Expiry handling** (TTL or scheduled cleanup)
- **Privacy levels** (public/unlisted/private)
- **Content storage** (DB for small, S3 for large)

### Common Mistakes
- Not handling short code collisions
- Missing expiry logic
- Storing large content in DB
- No privacy controls
