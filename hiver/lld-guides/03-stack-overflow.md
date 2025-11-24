# Design Stack Overflow Q&A System

**Role:** SDE-2 | **Year:** Jul 2025 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Post questions** with title, body, tags
- **Answer questions** with text, code snippets
- **Vote** on questions/answers (upvote/downvote)
- **Accept answer** (by question author)
- **Comment** on questions/answers
- **Search** questions by tags, keywords
- **Reputation system** (earn points for activity)

### Non-Functional Requirements
- Real-time vote count updates
- Prevent vote manipulation
- Scale to millions of questions

### Assumptions
- Users must be registered
- One accepted answer per question
- Vote: +1 or -1 per user per post
- Reputation: +10 for upvote, -2 for downvote
- Tags: Max 5 per question

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String username;
    String email;
    int reputation;
    LocalDateTime joinedDate;
}

class Question {
    String id;
    String title;
    String body;
    User author;
    List<Tag> tags;
    int voteCount;
    int viewCount;
    int answerCount;
    String acceptedAnswerId;
    LocalDateTime createdAt;
    LocalDateTime updatedAt;
}

class Answer {
    String id;
    String questionId;
    String body;
    User author;
    int voteCount;
    boolean isAccepted;
    LocalDateTime createdAt;
    LocalDateTime updatedAt;
}

class Comment {
    String id;
    String parentId;      // Question or Answer ID
    CommentType type;     // QUESTION_COMMENT, ANSWER_COMMENT
    String text;
    User author;
    LocalDateTime createdAt;
}

class Vote {
    String id;
    String userId;
    String targetId;      // Question or Answer ID
    VoteType type;        // QUESTION_VOTE, ANSWER_VOTE
    int value;            // +1 or -1
    LocalDateTime votedAt;
}

class Tag {
    String id;
    String name;
    String description;
    int questionCount;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface QuestionService {
    Question postQuestion(String userId, String title, String body, List<String> tags);
    Question getQuestion(String questionId);
    List<Question> searchQuestions(String keyword, List<String> tags, SortBy sort);
    boolean deleteQuestion(String userId, String questionId);
}

interface AnswerService {
    Answer postAnswer(String userId, String questionId, String body);
    boolean acceptAnswer(String userId, String questionId, String answerId);
    boolean deleteAnswer(String userId, String answerId);
}

interface VoteService {
    void upvote(String userId, String targetId, VoteType type);
    void downvote(String userId, String targetId, VoteType type);
    void removeVote(String userId, String targetId, VoteType type);
}

interface CommentService {
    Comment addComment(String userId, String parentId, CommentType type, String text);
}
```

### Flow: Post Question
1. Validate user logged in
2. Validate title (10-150 chars), body (30+ chars)
3. Validate tags (1-5 tags, existing tags only)
4. Create Question entity
5. Update tag question counts
6. Return question with ID

### Flow: Post Answer
1. Validate question exists
2. Validate user logged in
3. Create Answer entity
4. Increment question.answerCount
5. Notify question author
6. Return answer

### Flow: Vote (Upvote/Downvote)
1. Check if user already voted
   - **No vote**: Create new vote
   - **Same vote**: Remove vote (toggle)
   - **Opposite vote**: Update vote
2. Update target's voteCount
3. Update author's reputation
   - Question upvote: +5 rep
   - Answer upvote: +10 rep
   - Downvote: -2 rep
4. Return updated vote count

### Flow: Accept Answer
1. Validate user is question author
2. Validate answer belongs to question
3. If another answer accepted: Unaccept it
4. Mark answer as accepted
5. Update question.acceptedAnswerId
6. Award +15 rep to answer author

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE users (id, username, email, reputation, joined_date);
CREATE TABLE questions (id, title, body, author_id, vote_count, view_count, answer_count, accepted_answer_id, created_at);
CREATE TABLE answers (id, question_id, body, author_id, vote_count, is_accepted, created_at);
CREATE TABLE votes (id, user_id, target_id, vote_type, value, voted_at);
CREATE TABLE comments (id, parent_id, comment_type, text, author_id, created_at);
CREATE TABLE tags (id, name, description, question_count);
CREATE TABLE question_tags (question_id, tag_id);

-- Search questions by tag
SELECT q.* FROM questions q
JOIN question_tags qt ON q.id = qt.question_id
JOIN tags t ON qt.tag_id = t.id
WHERE t.name IN ('java', 'spring')
ORDER BY q.vote_count DESC, q.created_at DESC
LIMIT 20;

-- Get question with answers (sorted by votes)
SELECT a.*, u.username, u.reputation
FROM answers a
JOIN users u ON a.author_id = u.id
WHERE a.question_id = ?
ORDER BY a.is_accepted DESC, a.vote_count DESC;

-- Get user's vote on a question
SELECT value FROM votes
WHERE user_id = ? AND target_id = ? AND vote_type = 'QUESTION_VOTE';

-- Top users by reputation
SELECT username, reputation
FROM users
ORDER BY reputation DESC
LIMIT 10;

-- Trending questions (most votes in last 7 days)
SELECT q.id, q.title, q.vote_count
FROM questions q
WHERE q.created_at > NOW() - INTERVAL 7 DAY
ORDER BY q.vote_count DESC
LIMIT 20;
```

---

## 5. Concurrency Handling

### Problem Areas
1. **Concurrent votes** on same question/answer
2. **Multiple accept answer** attempts
3. **Reputation updates** race condition

### Solution 1: Vote Count - Optimistic Locking
```java
class Question {
    @Version
    int version;
    int voteCount;
}

@Transactional
public void upvote(String userId, String questionId) {
    // Check existing vote
    Vote existingVote = voteRepo.findByUserAndTarget(userId, questionId);
    
    if (existingVote != null && existingVote.value == 1) {
        // Remove upvote
        voteRepo.delete(existingVote);
        questionRepo.decrementVoteCount(questionId);  // Uses @Version
    } else if (existingVote != null && existingVote.value == -1) {
        // Change downvote to upvote
        existingVote.value = 1;
        voteRepo.save(existingVote);
        questionRepo.incrementVoteCount(questionId, 2);  // +2 net change
    } else {
        // New upvote
        voteRepo.save(new Vote(userId, questionId, 1));
        questionRepo.incrementVoteCount(questionId);
    }
}
```

**SQL with optimistic locking:**
```sql
UPDATE questions 
SET vote_count = vote_count + ?, version = version + 1
WHERE id = ? AND version = ?;
```

### Solution 2: Accept Answer - Database Constraint
```sql
-- Unique constraint ensures only one accepted answer
ALTER TABLE answers ADD CONSTRAINT unique_accepted 
UNIQUE (question_id, is_accepted) WHERE is_accepted = true;
```

```java
@Transactional
public void acceptAnswer(String userId, String questionId, String answerId) {
    Question q = questionRepo.findById(questionId);
    if (!q.author.id.equals(userId)) {
        throw new UnauthorizedException();
    }
    
    // Unaccept previous
    if (q.acceptedAnswerId != null) {
        answerRepo.updateAccepted(q.acceptedAnswerId, false);
    }
    
    // Accept new (DB constraint prevents duplicates)
    answerRepo.updateAccepted(answerId, true);
    questionRepo.updateAcceptedAnswer(questionId, answerId);
}
```

### Solution 3: Reputation - Atomic Updates
```java
// Use atomic increment
UPDATE users SET reputation = reputation + ? WHERE id = ?;

// Or use Redis for real-time updates
redisTemplate.opsForValue().increment("user:rep:" + userId, delta);
```

---

## 6. State & Validation Logic

### Question States
```
DRAFT → PUBLISHED (on post)
PUBLISHED → CLOSED (by moderator/author)
PUBLISHED → DELETED (soft delete)
```

### Answer States
```
POSTED → ACCEPTED (by question author)
ACCEPTED → UNACCEPTED (if another accepted)
POSTED → DELETED
```

### Validations
1. **Post Question**
   - Title: 10-150 chars
   - Body: 30+ chars
   - Tags: 1-5, must exist
   - User authenticated

2. **Post Answer**
   - Question not closed/deleted
   - Body: 30+ chars
   - User authenticated

3. **Vote**
   - User can't vote own post
   - One vote per user per post
   - User must have min reputation (15+)

4. **Accept Answer**
   - Only question author can accept
   - Answer belongs to question
   - Question not deleted

5. **Comment**
   - Max 600 chars
   - Parent exists and not deleted

### Edge Cases
- **Vote toggle**: User clicks upvote twice → Remove vote
- **Change vote**: Upvote → Downvote (net change: -2)
- **Accept different answer**: Unaccept previous
- **Delete question with answers**: Cascade or prevent?
- **Reputation goes negative**: Allow (min 1)
- **Duplicate questions**: Show similar questions during post

---

## 7. Improvements

### After Core Flow
1. **Full-Text Search**
   - Elasticsearch for question search
   - Index title, body, tags
   - Fuzzy matching, relevance scoring

2. **Badges & Achievements**
   - Bronze/Silver/Gold badges
   - "First Answer", "Popular Question"
   - Gamification for engagement

3. **Duplicate Detection**
   - ML model to find similar questions
   - Suggest before posting
   - Link related questions

4. **Moderation Tools**
   - Flag inappropriate content
   - Close/reopen questions
   - Edit history tracking

5. **Real-time Notifications**
   - WebSocket for vote updates
   - Email for answers/comments
   - Push notifications

6. **Caching Strategy**
   - Cache hot questions (Redis)
   - Cache user reputation
   - Invalidate on vote/answer

7. **Rate Limiting**
   - Max 5 questions/day for new users
   - Max 50 votes/day
   - Prevent spam

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 10 min
- APIs + Flows: 12 min
- Concurrency: 15 min
- SQL: 10 min
- Edge cases: 8 min

### Key Points to Emphasize
- Vote toggle logic (upvote twice = remove)
- Optimistic locking for vote counts
- Reputation calculation
- Accept answer uniqueness constraint
- Search by tags (many-to-many relationship)

### Common Mistakes
- Forgetting vote toggle behavior
- Not preventing self-voting
- Missing reputation updates
- Allowing multiple accepted answers
- Not handling vote change (upvote → downvote)
