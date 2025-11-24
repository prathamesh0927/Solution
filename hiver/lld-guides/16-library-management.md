# Design Library Management System

**Role:** SDE-2 | **Year:** Jun 2024 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Search books** by title, author, ISBN
- **Issue book** to member
- **Return book** with late fee calculation
- **Reserve book** if unavailable
- **Member management** (add, remove, suspend)
- **Fine calculation** for overdue books

### Non-Functional Requirements
- Handle 10K+ books
- Support 1000+ members
- Real-time availability

### Assumptions
- Issue period: 14 days
- Fine: $1/day after due date
- Max 5 books per member
- Max 3 reservations per member

---

## 2. Entities & Data Models

```java
class Book {
    String isbn;
    String title;
    String author;
    String publisher;
    int totalCopies;
    int availableCopies;
    BookCategory category;
}

class BookItem {
    String id;
    String isbn;
    BookStatus status;  // AVAILABLE, ISSUED, RESERVED, LOST
    String rackLocation;
}

enum BookStatus { AVAILABLE, ISSUED, RESERVED, LOST, MAINTENANCE }
enum BookCategory { FICTION, NON_FICTION, SCIENCE, HISTORY }

class Member {
    String id;
    String name;
    String email;
    MembershipType type;  // STUDENT, FACULTY, GUEST
    MemberStatus status;  // ACTIVE, SUSPENDED, EXPIRED
    int booksIssued;
    double outstandingFine;
}

class BookIssue {
    String id;
    String bookItemId;
    String memberId;
    LocalDate issueDate;
    LocalDate dueDate;
    LocalDate returnDate;
    IssueStatus status;  // ISSUED, RETURNED, OVERDUE
    double fine;
}

class Reservation {
    String id;
    String isbn;
    String memberId;
    LocalDateTime reservedAt;
    ReservationStatus status;  // PENDING, FULFILLED, CANCELLED, EXPIRED
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface LibraryService {
    List<Book> searchBooks(String query, SearchType type);
    BookIssue issueBook(String memberId, String bookItemId);
    double returnBook(String issueId);
    Reservation reserveBook(String memberId, String isbn);
    void cancelReservation(String reservationId);
}

interface MemberService {
    Member addMember(String name, String email, MembershipType type);
    void suspendMember(String memberId);
    double payFine(String memberId, double amount);
}
```

### Flow: Issue Book
1. Validate member (active, not suspended)
2. Check member limit (max 5 books)
3. Check outstanding fines (< $10)
4. Find available book item
5. Mark book as ISSUED
6. Create BookIssue record
7. Calculate due date (14 days)
8. Decrement availableCopies
9. Increment member.booksIssued

### Flow: Return Book
1. Get BookIssue record
2. Calculate fine if overdue
   - Fine = days_overdue × $1
3. Mark book as AVAILABLE
4. Update BookIssue (returnDate, fine)
5. Increment availableCopies
6. Decrement member.booksIssued
7. Check if any reservations exist
   - If yes: Notify first in queue
8. Return fine amount

### Flow: Reserve Book
1. Validate member (max 3 reservations)
2. Check if book available
   - If available: Issue directly
   - If not: Create reservation
3. Add to reservation queue
4. When book returned: Notify member
5. Hold book for 24 hours
6. If not picked up: Next in queue

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE books (
    isbn VARCHAR(20) PRIMARY KEY,
    title VARCHAR(255),
    author VARCHAR(255),
    publisher VARCHAR(100),
    total_copies INT,
    available_copies INT,
    category VARCHAR(50),
    INDEX idx_title (title),
    INDEX idx_author (author)
);

CREATE TABLE book_items (
    id VARCHAR(36) PRIMARY KEY,
    isbn VARCHAR(20),
    status ENUM('AVAILABLE', 'ISSUED', 'RESERVED', 'LOST'),
    rack_location VARCHAR(50),
    INDEX idx_isbn_status (isbn, status)
);

CREATE TABLE members (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    membership_type ENUM('STUDENT', 'FACULTY', 'GUEST'),
    status ENUM('ACTIVE', 'SUSPENDED', 'EXPIRED'),
    books_issued INT DEFAULT 0,
    outstanding_fine DECIMAL(10,2) DEFAULT 0
);

CREATE TABLE book_issues (
    id VARCHAR(36) PRIMARY KEY,
    book_item_id VARCHAR(36),
    member_id VARCHAR(36),
    issue_date DATE,
    due_date DATE,
    return_date DATE,
    status ENUM('ISSUED', 'RETURNED', 'OVERDUE'),
    fine DECIMAL(10,2) DEFAULT 0,
    INDEX idx_member (member_id, status),
    INDEX idx_due_date (due_date, status)
);

CREATE TABLE reservations (
    id VARCHAR(36) PRIMARY KEY,
    isbn VARCHAR(20),
    member_id VARCHAR(36),
    reserved_at TIMESTAMP,
    status ENUM('PENDING', 'FULFILLED', 'CANCELLED', 'EXPIRED'),
    INDEX idx_isbn_status (isbn, status, reserved_at)
);

-- Search books
SELECT * FROM books
WHERE title LIKE ? OR author LIKE ?
ORDER BY title;

-- Get available book item
SELECT id FROM book_items
WHERE isbn = ? AND status = 'AVAILABLE'
LIMIT 1
FOR UPDATE;

-- Overdue books
SELECT bi.*, m.name, b.title
FROM book_issues bi
JOIN members m ON bi.member_id = m.id
JOIN book_items bit ON bi.book_item_id = bit.id
JOIN books b ON bit.isbn = b.isbn
WHERE bi.status = 'ISSUED' AND bi.due_date < CURDATE();

-- Reservation queue
SELECT * FROM reservations
WHERE isbn = ? AND status = 'PENDING'
ORDER BY reserved_at
LIMIT 1;

-- Member's issued books
SELECT b.title, bi.issue_date, bi.due_date
FROM book_issues bi
JOIN book_items bit ON bi.book_item_id = bit.id
JOIN books b ON bit.isbn = b.isbn
WHERE bi.member_id = ? AND bi.status = 'ISSUED';
```

---

## 5. Concurrency Handling

### Problem: Multiple Members Issue Same Book
**Solution: Row Lock**
```sql
SELECT id FROM book_items
WHERE isbn = ? AND status = 'AVAILABLE'
LIMIT 1
FOR UPDATE;
```

```java
@Transactional
public BookIssue issueBook(String memberId, String isbn) {
    BookItem item = bookItemRepo.findAvailableWithLock(isbn);
    if (item == null) throw new BookUnavailableException();
    
    item.status = BookStatus.ISSUED;
    bookItemRepo.save(item);
    
    BookIssue issue = new BookIssue(memberId, item.id);
    return issueRepo.save(issue);
}
```

### Problem: Concurrent Reservation
**Solution: Optimistic Locking**
```java
class Book {
    @Version
    int version;
    int availableCopies;
}
```

---

## 6. State & Validation Logic

### BookItem States
```
AVAILABLE → ISSUED (member borrows)
ISSUED → AVAILABLE (member returns)
AVAILABLE → RESERVED (member reserves)
RESERVED → ISSUED (member picks up)
* → LOST (book lost)
```

### Validations
- **Issue**: Member active, limit not exceeded, no high fines
- **Return**: Issue exists, not already returned
- **Reserve**: Book not available, member limit not exceeded

### Edge Cases
- **Lost book**: Charge replacement cost
- **Damaged book**: Partial fine
- **Reservation expired**: Cancel after 24 hours
- **Member suspended**: Can't issue, must return all
- **Fine waiver**: Admin can waive fines

---

## 7. Improvements

1. **Recommendation Engine**: Suggest books based on history
2. **Digital Books**: E-book lending
3. **Renewal**: Extend due date if no reservations
4. **Notifications**: Email/SMS for due dates
5. **Analytics**: Popular books, peak times
6. **Self-checkout**: Kiosk for issue/return

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Issue/Return flows: 15 min
- Reservation: 8 min
- Concurrency: 10 min
- SQL: 10 min
- Edge cases: 4 min

### Key Points
- **BookItem vs Book** (multiple copies)
- **Fine calculation** (days overdue)
- **Reservation queue** (FIFO)
- **Row locking** for book assignment
- **Member limits** (books, reservations, fines)

### Common Mistakes
- Not distinguishing Book vs BookItem
- Missing concurrent issue handling
- Forgetting reservation expiry
- No fine calculation
- Not checking member limits
