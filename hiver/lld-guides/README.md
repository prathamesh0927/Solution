# LLD Interview Preparation Guide - Hiver Framework

Complete collection of 24 Low-Level Design questions with detailed solutions following the Hiver interview framework.

## Framework Structure

Each guide follows this consistent structure:
1. **Requirements + Assumptions** - Clear problem definition
2. **Entities & Data Models** - Core classes and relationships
3. **APIs + Flow Design** - Interface design and execution flows
4. **SQL / Query Comfort** - Database schema and queries
5. **Concurrency Handling** - Thread safety and distributed systems
6. **State & Validation Logic** - State machines and edge cases
7. **Improvements** - Scalability and enhancements

---

## Question Index

### System Design Fundamentals

1. **[Cache Client (Redis-like)](./01-cache-client.md)**
   - LRU/LFU eviction policies
   - TTL management
   - Thread-safe operations
   - O(1) performance

2. **[URL Shortener (TinyURL)](./04-url-shortener.md)**
   - Short code generation (Base62)
   - Counter vs Hash vs Random
   - Analytics tracking
   - Custom aliases

3. **[Key-Value Store](./15-key-value-store.md)**
   - In-memory storage
   - TTL and expiration
   - Transactions (MULTI/EXEC)
   - Multiple data types

4. **[Rate Limiter](./08-rate-limiter.md)**
   - Token Bucket algorithm
   - Sliding Window Counter
   - Distributed rate limiting
   - Redis Lua scripts

---

### E-Commerce & Booking Systems

5. **[Movie Ticket Booking](./02-movie-ticket-booking.md)**
   - Seat selection and blocking
   - Concurrent booking prevention
   - Payment integration
   - Show management

6. **[Parking Lot System](./06-parking-lot.md)**
   - Multi-floor parking
   - Slot assignment strategies
   - Entry/exit flow
   - Pricing calculation

7. **[Library Management](./16-library-management.md)**
   - Book issue/return
   - Fine calculation
   - Reservation queue
   - Member management

---

### Social & Communication

8. **[Stack Overflow Q&A](./03-stack-overflow.md)**
   - Questions and answers
   - Voting system
   - Reputation calculation
   - Accept answer logic

9. **[WhatsApp Chat](./07-whatsapp-chat.md)**
   - 1:1 and group messaging
   - Message status (sent/delivered/read)
   - Real-time delivery
   - Media sharing

10. **[Notification Service](./09-notification-service.md)**
    - Multi-channel (Push/Email/SMS)
    - Template management
    - Retry logic
    - User preferences

11. **[Chirp (Location Feed)](./24-chirp-location-feed.md)**
    - Location-based posts
    - Geospatial queries
    - Feed generation
    - Follow system

---

### Search & Discovery

12. **[Autocomplete/Typeahead](./05-autocomplete-typeahead.md)**
    - Trie data structure
    - Prefix matching
    - Frequency-based ranking
    - Real-time suggestions

13. **[File System (Google Drive)](./10-file-system.md)**
    - Upload/download files
    - Folder hierarchy
    - Sharing and permissions
    - Version history

---

### Gaming Systems

14. **[Chess Game](./11-chess-game.md)**
    - Piece movement rules
    - Check/checkmate detection
    - Move validation
    - Game state management

15. **[Snake and Ladder](./18-snake-ladder.md)**
    - Turn-based gameplay
    - Snake/ladder mechanics
    - Win condition
    - Dice rolling

16. **[Tic-Tac-Toe](./23-tic-tac-toe.md)**
    - 3x3 board
    - Win detection
    - Turn management
    - Draw condition

17. **[Cricbuzz Scoreboard](./19-cricbuzz-scoreboard.md)**
    - Ball-by-ball updates
    - Player statistics
    - Live scoring
    - Match management

---

### Infrastructure & Utilities

18. **[Elevator System](./12-elevator-system.md)**
    - Dispatch algorithms (SCAN)
    - Multi-elevator coordination
    - Direction-based queues
    - Floor request handling

19. **[Logger System](./13-logger-system.md)**
    - Log levels and filtering
    - Multiple sinks (Console/File/DB)
    - Async logging
    - File rotation

20. **[Task Scheduler (Cron)](./14-task-scheduler.md)**
    - Cron expression parsing
    - Recurring tasks
    - Retry mechanism
    - Priority queue

---

### Marketplace & Transactions

21. **[Ride Sharing (Uber Lite)](./17-ride-sharing.md)**
    - Driver-rider matching
    - Geospatial queries
    - Fare calculation
    - Real-time tracking

22. **[Splitwise (Expense Split)](./21-splitwise.md)**
    - Equal/Exact/Percentage splits
    - Balance calculation
    - Debt simplification
    - Settlement tracking

23. **[Pastebin](./20-pastebin.md)**
    - Text sharing
    - Short URL generation
    - Expiration handling
    - Syntax highlighting

24. **[Vending Machine](./22-vending-machine.md)**
    - State machine design
    - Payment handling
    - Change calculation
    - Inventory management

---

## Interview Preparation Tips

### Time Management (60-minute interview)
- **Requirements**: 5 minutes
- **Entities**: 8-10 minutes
- **APIs + Flows**: 12-15 minutes
- **Concurrency**: 10-15 minutes
- **SQL**: 8-10 minutes
- **Edge Cases**: 5-10 minutes
- **Improvements**: 5-7 minutes

### Key Focus Areas

#### 1. Concurrency Handling
- Pessimistic locking (SELECT FOR UPDATE)
- Optimistic locking (Version field)
- Distributed locks (Redis)
- Atomic operations
- Thread-safe data structures

#### 2. Database Design
- Proper indexing
- Normalized schema
- Query optimization
- Handling relationships (1:1, 1:N, N:M)

#### 3. State Management
- Clear state machines
- Valid state transitions
- Validation at each step
- Error handling

#### 4. Scalability Patterns
- Caching strategies
- Async processing
- Message queues
- Load balancing
- Database sharding

### Common Mistakes to Avoid

1. **Not handling concurrent access** - Always discuss locking strategies
2. **Missing edge cases** - Think about failures, timeouts, invalid inputs
3. **Overcomplicating** - Start simple, add complexity when asked
4. **Ignoring SQL** - Be ready to write queries and explain indexes
5. **No validation** - Always validate inputs and state transitions
6. **Forgetting cleanup** - Expired data, soft deletes, archival

### Design Patterns to Know

- **Strategy Pattern**: Different algorithms (payment methods, eviction policies)
- **Factory Pattern**: Object creation (transactions, notifications)
- **Observer Pattern**: Event notifications (subscribers, listeners)
- **State Pattern**: State machines (game states, order status)
- **Singleton Pattern**: Single instance (config, connection pool)
- **Command Pattern**: Undo/redo operations

---

## Quick Reference

### Concurrency Solutions
```java
// Pessimistic Lock
SELECT * FROM table WHERE id = ? FOR UPDATE;

// Optimistic Lock
@Version int version;

// Atomic Increment
UPDATE table SET count = count + 1 WHERE id = ?;

// Redis Lock
SET lock_key value NX EX 10
```

### Common SQL Patterns
```sql
-- Pagination
SELECT * FROM table ORDER BY created_at DESC LIMIT 20 OFFSET 40;

-- Aggregation
SELECT category, COUNT(*) FROM table GROUP BY category;

-- Join with filter
SELECT t1.*, t2.name FROM table1 t1
JOIN table2 t2 ON t1.id = t2.table1_id
WHERE t1.status = 'ACTIVE';

-- Cleanup old data
DELETE FROM table WHERE created_at < NOW() - INTERVAL 30 DAY;
```

### Time Complexity Goals
- **GET/PUT operations**: O(1)
- **Search**: O(log n) with index
- **Range queries**: O(log n + k) where k = results
- **Aggregations**: O(n) but cached

---

## Study Plan

### Week 1: Fundamentals (Questions 1-8)
- Cache, URL Shortener, Stack Overflow
- Rate Limiter, Autocomplete, Parking Lot
- WhatsApp, Movie Booking

### Week 2: Advanced Systems (Questions 9-16)
- Notification Service, File System
- Chess, Elevator, Logger, Task Scheduler
- Key-Value Store, Library Management

### Week 3: Specialized Systems (Questions 17-24)
- Ride Sharing, Snake & Ladder, Cricbuzz
- Pastebin, Splitwise, Vending Machine
- Tic-Tac-Toe, Chirp

### Daily Practice
1. Pick one question
2. Spend 60 minutes designing
3. Write code for critical components
4. Review concurrency and edge cases
5. Compare with provided solution

---

## Additional Resources

### Books
- "Designing Data-Intensive Applications" by Martin Kleppmann
- "System Design Interview" by Alex Xu
- "Head First Design Patterns"

### Practice Platforms
- LeetCode System Design
- Educative.io (Grokking the System Design Interview)
- InterviewBit

### Key Concepts to Master
- CAP Theorem
- ACID vs BASE
- Consistent Hashing
- Load Balancing
- Caching Strategies
- Message Queues
- Database Indexing
- API Design

---

## Contributing

This guide is based on actual interview experiences from Hiver (SDE-2 role, 2023-2025). The framework emphasizes:
- Practical implementation over theory
- Concurrency as a critical evaluation point
- SQL comfort and query design
- State management and validation
- Incremental complexity

Good luck with your interviews! 🚀
