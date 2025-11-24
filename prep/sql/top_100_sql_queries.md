# Top 100 SQL Queries for Interviews - Library Management System

## Table of Contents
1. [Database Schema](#database-schema)
2. [Sample Data](#sample-data)
3. [SQL Queries by Topic](#sql-queries-by-topic)
   - Basic SELECT Queries (1-10)
   - WHERE Clause and Filtering (11-25)
   - ORDER BY and Sorting (26-35)
   - JOIN Operations (36-50)
   - GROUP BY and Aggregates (51-60)
   - Subqueries (61-70)
   - Advanced Queries (71-80)
   - Window Functions (81-90)
   - Complex Real-World Scenarios (91-100)

---

## Database Schema

### Entity Relationships
```
Members (1) ----< (N) Borrowing (N) >---- (1) Books (N) >---- (1) Authors
                                                  |
                                                  ├---- (1) Publishers
                                                  └---- (1) Categories
Members (1) ----< (N) Reservations (N) >---- (1) Books
Members (1) ----< (N) Book_Reviews (N) >---- (1) Books
Members (1) ----< (N) Fines
```

### Table Definitions

```sql
-- 1. Members Table
CREATE TABLE members (
    member_id INT PRIMARY KEY,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    email VARCHAR(100),
    phone VARCHAR(15),
    address VARCHAR(200),
    membership_date DATE,
    membership_type VARCHAR(20), -- 'STANDARD', 'PREMIUM', 'STUDENT'
    status VARCHAR(20) -- 'ACTIVE', 'INACTIVE', 'SUSPENDED'
);

-- 2. Authors Table
CREATE TABLE authors (
    author_id INT PRIMARY KEY,
    author_name VARCHAR(100),
    country VARCHAR(50),
    birth_year INT
);

-- 3. Publishers Table
CREATE TABLE publishers (
    publisher_id INT PRIMARY KEY,
    publisher_name VARCHAR(100),
    country VARCHAR(50),
    established_year INT
);

-- 4. Categories Table
CREATE TABLE categories (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(50),
    description VARCHAR(200)
);

-- 5. Books Table
CREATE TABLE books (
    book_id INT PRIMARY KEY,
    title VARCHAR(200),
    isbn VARCHAR(20),
    author_id INT,
    publisher_id INT,
    category_id INT,
    publication_year INT,
    pages INT,
    copies_available INT,
    total_copies INT,
    price DECIMAL(10,2),
    FOREIGN KEY (author_id) REFERENCES authors(author_id),
    FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- 6. Borrowing Table
CREATE TABLE borrowing (
    borrow_id INT PRIMARY KEY,
    member_id INT,
    book_id INT,
    borrow_date DATE,
    due_date DATE,
    return_date DATE,
    fine_amount DECIMAL(10,2),
    status VARCHAR(20), -- 'BORROWED', 'RETURNED', 'OVERDUE'
    FOREIGN KEY (member_id) REFERENCES members(member_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
);

-- 7. Reservations Table
CREATE TABLE reservations (
    reservation_id INT PRIMARY KEY,
    member_id INT,
    book_id INT,
    reservation_date DATE,
    status VARCHAR(20), -- 'PENDING', 'FULFILLED', 'CANCELLED'
    FOREIGN KEY (member_id) REFERENCES members(member_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
);

-- 8. Staff Table
CREATE TABLE staff (
    staff_id INT PRIMARY KEY,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    position VARCHAR(50),
    salary DECIMAL(10,2),
    hire_date DATE,
    email VARCHAR(100),
    department VARCHAR(50)
);

-- 9. Book_Reviews Table
CREATE TABLE book_reviews (
    review_id INT PRIMARY KEY,
    book_id INT,
    member_id INT,
    rating INT, -- 1 to 5
    review_text TEXT,
    review_date DATE,
    FOREIGN KEY (book_id) REFERENCES books(book_id),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
);

-- 10. Fines Table
CREATE TABLE fines (
    fine_id INT PRIMARY KEY,
    member_id INT,
    borrow_id INT,
    fine_amount DECIMAL(10,2),
    fine_date DATE,
    payment_status VARCHAR(20), -- 'PAID', 'UNPAID', 'WAIVED'
    payment_date DATE,
    FOREIGN KEY (member_id) REFERENCES members(member_id),
    FOREIGN KEY (borrow_id) REFERENCES borrowing(borrow_id)
);
```

---

## Sample Data

```sql
-- Insert Members
INSERT INTO members VALUES 
(1, 'John', 'Doe', 'john.doe@email.com', '1234567890', '123 Main St', '2023-01-15', 'STANDARD', 'ACTIVE'),
(2, 'Jane', 'Smith', 'jane.smith@email.com', '2345678901', '456 Oak Ave', '2023-02-20', 'PREMIUM', 'ACTIVE'),
(3, 'Bob', 'Johnson', 'bob.j@email.com', '3456789012', '789 Pine Rd', '2023-03-10', 'STUDENT', 'ACTIVE'),
(4, 'Alice', 'Williams', 'alice.w@email.com', '4567890123', '321 Elm St', '2023-04-05', 'STANDARD', 'INACTIVE'),
(5, 'Charlie', 'Brown', 'charlie.b@email.com', '5678901234', '654 Maple Dr', '2023-05-12', 'PREMIUM', 'ACTIVE'),
(6, 'Diana', 'Davis', 'diana.d@email.com', '6789012345', '987 Birch Ln', '2023-06-18', 'STUDENT', 'SUSPENDED'),
(7, 'Eva', 'Martinez', 'eva.m@email.com', '7890123456', '147 Cedar Way', '2023-07-22', 'STANDARD', 'ACTIVE'),
(8, 'Frank', 'Garcia', 'frank.g@email.com', '8901234567', '258 Spruce Ct', '2023-08-30', 'PREMIUM', 'ACTIVE'),
(9, 'Grace', 'Lopez', 'grace.l@email.com', '9012345678', '369 Willow Blvd', '2023-09-14', 'STUDENT', 'ACTIVE'),
(10, 'Henry', 'Wilson', 'henry.w@email.com', '0123456789', '741 Ash St', '2023-10-08', 'STANDARD', 'ACTIVE');

-- Insert Authors
INSERT INTO authors VALUES 
(1, 'J.K. Rowling', 'UK', 1965),
(2, 'George Orwell', 'UK', 1903),
(3, 'J.R.R. Tolkien', 'UK', 1892),
(4, 'Agatha Christie', 'UK', 1890),
(5, 'Stephen King', 'USA', 1947),
(6, 'Dan Brown', 'USA', 1964),
(7, 'Paulo Coelho', 'Brazil', 1947),
(8, 'Haruki Murakami', 'Japan', 1949),
(9, 'Gabriel Garcia Marquez', 'Colombia', 1927),
(10, 'Margaret Atwood', 'Canada', 1939);

-- Insert Publishers
INSERT INTO publishers VALUES 
(1, 'Penguin Random House', 'USA', 1927),
(2, 'HarperCollins', 'USA', 1989),
(3, 'Simon & Schuster', 'USA', 1924),
(4, 'Macmillan Publishers', 'UK', 1843),
(5, 'Hachette Book Group', 'USA', 2006),
(6, 'Scholastic Corporation', 'USA', 1920),
(7, 'Oxford University Press', 'UK', 1586),
(8, 'Cambridge University Press', 'UK', 1534),
(9, 'Wiley', 'USA', 1807),
(10, 'Springer Nature', 'Germany', 2015);

-- Insert Categories
INSERT INTO categories VALUES 
(1, 'Fiction', 'Fictional literature including novels and short stories'),
(2, 'Science Fiction', 'Speculative fiction based on science and technology'),
(3, 'Mystery', 'Crime and detective fiction'),
(4, 'Fantasy', 'Fantasy and magical realism'),
(5, 'Biography', 'Life stories and memoirs'),
(6, 'History', 'Historical events and analysis'),
(7, 'Science', 'Scientific literature and research'),
(8, 'Technology', 'Technology and computing books'),
(9, 'Self-Help', 'Personal development and motivation'),
(10, 'Children', 'Books for children and young adults');

-- Insert Books
INSERT INTO books VALUES 
(1, 'Harry Potter and the Philosopher''s Stone', '9780747532699', 1, 6, 4, 1997, 223, 3, 5, 19.99),
(2, '1984', '9780451524935', 2, 1, 2, 1949, 328, 2, 4, 14.99),
(3, 'The Lord of the Rings', '9780544003415', 3, 2, 4, 1954, 1178, 1, 3, 29.99),
(4, 'Murder on the Orient Express', '9780062693662', 4, 2, 3, 1934, 256, 4, 6, 12.99),
(5, 'The Shining', '9780307743657', 5, 1, 1, 1977, 447, 2, 5, 16.99),
(6, 'The Da Vinci Code', '9780307474278', 6, 1, 3, 2003, 454, 0, 4, 18.99),
(7, 'The Alchemist', '9780062315007', 7, 2, 1, 1988, 208, 5, 8, 13.99),
(8, 'Norwegian Wood', '9780375704024', 8, 1, 1, 1987, 296, 3, 4, 15.99),
(9, 'One Hundred Years of Solitude', '9780060883287', 9, 2, 1, 1967, 417, 2, 3, 17.99),
(10, 'The Handmaid''s Tale', '9780385490818', 10, 1, 2, 1985, 311, 1, 4, 15.99),
(11, 'Harry Potter and the Chamber of Secrets', '9780439064873', 1, 6, 4, 1998, 251, 4, 5, 19.99),
(12, 'Animal Farm', '9780451526342', 2, 1, 1, 1945, 112, 5, 6, 9.99),
(13, 'The Hobbit', '9780547928227', 3, 2, 4, 1937, 310, 3, 5, 14.99),
(14, 'And Then There Were None', '9780062073488', 4, 2, 3, 1939, 272, 2, 4, 11.99),
(15, 'It', '9781501142970', 5, 3, 1, 1986, 1138, 1, 3, 22.99);

-- Insert Borrowing Records
INSERT INTO borrowing VALUES 
(1, 1, 1, '2024-01-10', '2024-01-24', '2024-01-20', 0.00, 'RETURNED'),
(2, 2, 2, '2024-01-15', '2024-01-29', '2024-02-05', 30.00, 'RETURNED'),
(3, 3, 3, '2024-02-01', '2024-02-15', NULL, 0.00, 'OVERDUE'),
(4, 1, 4, '2024-02-10', '2024-02-24', '2024-02-22', 0.00, 'RETURNED'),
(5, 4, 5, '2024-02-15', '2024-03-01', NULL, 0.00, 'OVERDUE'),
(6, 5, 6, '2024-03-01', '2024-03-15', NULL, 0.00, 'BORROWED'),
(7, 2, 7, '2024-03-05', '2024-03-19', '2024-03-18', 0.00, 'RETURNED'),
(8, 6, 8, '2024-03-10', '2024-03-24', NULL, 0.00, 'OVERDUE'),
(9, 7, 9, '2024-03-15', '2024-03-29', NULL, 0.00, 'BORROWED'),
(10, 8, 10, '2024-03-20', '2024-04-03', '2024-04-02', 0.00, 'RETURNED'),
(11, 3, 11, '2024-03-25', '2024-04-08', NULL, 0.00, 'BORROWED'),
(12, 9, 12, '2024-04-01', '2024-04-15', NULL, 0.00, 'BORROWED'),
(13, 10, 13, '2024-04-05', '2024-04-19', NULL, 0.00, 'BORROWED'),
(14, 1, 14, '2024-04-10', '2024-04-24', NULL, 0.00, 'BORROWED'),
(15, 2, 15, '2024-04-15', '2024-04-29', NULL, 0.00, 'BORROWED');

-- Insert Reservations
INSERT INTO reservations VALUES 
(1, 3, 6, '2024-03-20', 'PENDING'),
(2, 4, 3, '2024-03-22', 'PENDING'),
(3, 5, 15, '2024-04-01', 'FULFILLED'),
(4, 7, 10, '2024-03-18', 'FULFILLED'),
(5, 9, 2, '2024-04-10', 'PENDING'),
(6, 10, 1, '2024-04-12', 'CANCELLED');

-- Insert Staff
INSERT INTO staff VALUES 
(1, 'Sarah', 'Thompson', 'Librarian', 45000.00, '2020-01-15', 'sarah.t@library.com', 'Operations'),
(2, 'Michael', 'Chen', 'Assistant Librarian', 35000.00, '2021-03-20', 'michael.c@library.com', 'Operations'),
(3, 'Emily', 'Rodriguez', 'Library Manager', 60000.00, '2019-06-01', 'emily.r@library.com', 'Management'),
(4, 'David', 'Kim', 'Technical Support', 40000.00, '2022-02-10', 'david.k@library.com', 'IT'),
(5, 'Lisa', 'Anderson', 'Acquisitions Specialist', 42000.00, '2020-09-15', 'lisa.a@library.com', 'Acquisitions');

-- Insert Book Reviews
INSERT INTO book_reviews VALUES 
(1, 1, 1, 5, 'Absolutely magical! A must-read for all ages.', '2024-01-25'),
(2, 2, 2, 5, 'Dystopian masterpiece. Still relevant today.', '2024-02-10'),
(3, 3, 3, 4, 'Epic fantasy adventure. A bit long but worth it.', '2024-02-20'),
(4, 4, 1, 4, 'Classic mystery. Great plot twists.', '2024-02-28'),
(5, 5, 4, 3, 'Good horror but too scary for me.', '2024-03-10'),
(6, 7, 2, 5, 'Life-changing book. Highly recommended.', '2024-03-22'),
(7, 7, 5, 5, 'Beautiful and inspiring story.', '2024-04-01'),
(8, 8, 6, 4, 'Intriguing plot. Kept me engaged throughout.', '2024-03-28'),
(9, 9, 7, 5, 'Masterpiece of magical realism.', '2024-04-05'),
(10, 10, 8, 4, 'Thought-provoking and chilling.', '2024-04-08');

-- Insert Fines
INSERT INTO fines VALUES 
(1, 2, 2, 30.00, '2024-02-06', 'PAID', '2024-02-10'),
(2, 3, 3, 45.00, '2024-02-20', 'UNPAID', NULL),
(3, 4, 5, 60.00, '2024-03-10', 'UNPAID', NULL),
(4, 6, 8, 15.00, '2024-03-30', 'WAIVED', '2024-04-01');
```

---

## SQL Queries by Topic

### 1. Basic SELECT Queries (1-10)

#### Query 1: Retrieve All Members
**Question:** Get all member details from the library.

```sql
SELECT * FROM members;
```

**Result:** Returns all 10 members with their complete information.

---

#### Query 2: Select Specific Columns
**Question:** Get the names and email addresses of all members.

```sql
SELECT first_name, last_name, email FROM members;
```

**Result:** Returns only first_name, last_name, and email columns.

---

#### Query 3: SELECT with DISTINCT
**Question:** Find all unique membership types in the library.

```sql
SELECT DISTINCT membership_type FROM members;
```

**Result:** Returns 'STANDARD', 'PREMIUM', 'STUDENT'.

---

#### Query 4: COUNT Function
**Question:** How many books are in the library?

```sql
SELECT COUNT(*) AS total_books FROM books;
```

**Result:** total_books = 15

---

#### Query 5: SUM Function
**Question:** What is the total value of all books in the library?

```sql
SELECT SUM(price * total_copies) AS total_inventory_value FROM books;
```

**Result:** Calculates the total value of all book copies.

---

#### Query 6: AVG Function
**Question:** What is the average price of books in the library?

```sql
SELECT AVG(price) AS average_price FROM books;
```

**Result:** Returns the average book price (~$16.65).

---

#### Query 7: MAX Function
**Question:** What is the most expensive book in the library?

```sql
SELECT title, price FROM books 
WHERE price = (SELECT MAX(price) FROM books);
```

**Result:** Returns 'The Lord of the Rings' with price $29.99.

---

#### Query 8: MIN Function
**Question:** What is the cheapest book in the library?

```sql
SELECT title, price FROM books 
WHERE price = (SELECT MIN(price) FROM books);
```

**Result:** Returns 'Animal Farm' with price $9.99.

---

#### Query 9: String Concatenation with Aliases
**Question:** Get member full names with an alias.

```sql
SELECT 
    CONCAT(first_name, ' ', last_name) AS full_name,
    email AS contact_email
FROM members;
```

**Result:** Returns formatted full names and aliased email column.

---

#### Query 10: SELECT with LIMIT
**Question:** Get the first 5 books from the database.

```sql
SELECT * FROM books LIMIT 5;
```

**Result:** Returns the first 5 books.

---

### 2. WHERE Clause and Filtering (11-25)

#### Query 11: Simple WHERE Clause
**Question:** Find all active members.

```sql
SELECT * FROM members WHERE status = 'ACTIVE';
```

**Result:** Returns 7 active members.

---

#### Query 12: WHERE with Comparison Operators
**Question:** Find books published after 2000.

```sql
SELECT title, publication_year FROM books 
WHERE publication_year > 2000;
```

**Result:** Returns 'The Da Vinci Code' (2003).

---

#### Query 13: WHERE with AND
**Question:** Find premium active members.

```sql
SELECT * FROM members 
WHERE membership_type = 'PREMIUM' AND status = 'ACTIVE';
```

**Result:** Returns Jane Smith, Charlie Brown, and Frank Garcia.

---

#### Query 14: WHERE with OR
**Question:** Find members who are either suspended or inactive.

```sql
SELECT first_name, last_name, status FROM members 
WHERE status = 'SUSPENDED' OR status = 'INACTIVE';
```

**Result:** Returns Diana Davis (SUSPENDED) and Alice Williams (INACTIVE).

---

#### Query 15: WHERE with NOT
**Question:** Find all members who are not students.

```sql
SELECT first_name, last_name, membership_type FROM members 
WHERE NOT membership_type = 'STUDENT';
```

**Result:** Returns STANDARD and PREMIUM members only.

---

#### Query 16: IN Operator
**Question:** Find books in Fiction, Mystery, or Fantasy categories.

```sql
SELECT b.title, c.category_name 
FROM books b
JOIN categories c ON b.category_id = c.category_id
WHERE c.category_name IN ('Fiction', 'Mystery', 'Fantasy');
```

**Result:** Returns books in specified categories.

---

#### Query 17: BETWEEN Operator
**Question:** Find books published between 1950 and 2000.

```sql
SELECT title, publication_year 
FROM books 
WHERE publication_year BETWEEN 1950 AND 2000;
```

**Result:** Returns books like 'The Lord of the Rings', 'The Shining', etc.

---

#### Query 18: LIKE Operator (Pattern Matching)
**Question:** Find all books with "Harry Potter" in the title.

```sql
SELECT title FROM books 
WHERE title LIKE '%Harry Potter%';
```

**Result:** Returns both Harry Potter books.

---

#### Query 19: LIKE with Wildcards
**Question:** Find members whose first name starts with 'J'.

```sql
SELECT first_name, last_name FROM members 
WHERE first_name LIKE 'J%';
```

**Result:** Returns John Doe and Jane Smith.

---

#### Query 20: IS NULL
**Question:** Find all currently borrowed books (not yet returned).

```sql
SELECT b.borrow_id, m.first_name, m.last_name, bk.title
FROM borrowing b
JOIN members m ON b.member_id = m.member_id
JOIN books bk ON b.book_id = bk.book_id
WHERE b.return_date IS NULL;
```

**Result:** Returns all unreturned borrowings (9 records).

---

#### Query 21: IS NOT NULL
**Question:** Find all completed borrowing transactions.

```sql
SELECT borrow_id, member_id, book_id, return_date 
FROM borrowing 
WHERE return_date IS NOT NULL;
```

**Result:** Returns all returned borrowings (6 records).

---

#### Query 22: Complex WHERE with Multiple Conditions
**Question:** Find available books priced under $20 published after 1990.

```sql
SELECT title, price, publication_year, copies_available
FROM books
WHERE copies_available > 0 
  AND price < 20 
  AND publication_year > 1990;
```

**Result:** Returns matching books like 'Harry Potter and the Philosopher's Stone', 'The Alchemist'.

---

#### Query 23: WHERE with Arithmetic Operations
**Question:** Find books where less than 50% of copies are available.

```sql
SELECT title, copies_available, total_copies,
       ROUND((copies_available * 100.0 / total_copies), 2) AS availability_percent
FROM books
WHERE copies_available < (total_copies * 0.5);
```

**Result:** Returns books with low availability.

---

#### Query 24: Case-Insensitive Search
**Question:** Find members with email containing 'email' (case-insensitive).

```sql
SELECT first_name, last_name, email 
FROM members 
WHERE LOWER(email) LIKE '%email%';
```

**Result:** Returns all members with 'email' in their address.

---

#### Query 25: NOT IN Operator
**Question:** Find books that have never been borrowed.

```sql
SELECT title FROM books 
WHERE book_id NOT IN (SELECT DISTINCT book_id FROM borrowing);
```

**Result:** Returns books that have never been checked out.

---

### 3. ORDER BY and Sorting (26-35)

#### Query 26: ORDER BY Ascending
**Question:** List all books sorted by price (lowest to highest).

```sql
SELECT title, price FROM books 
ORDER BY price ASC;
```

**Result:** Returns books ordered by price ascending.

---

#### Query 27: ORDER BY Descending
**Question:** List all books sorted by publication year (newest first).

```sql
SELECT title, publication_year FROM books 
ORDER BY publication_year DESC;
```

**Result:** Returns books ordered by year descending.

---

#### Query 28: ORDER BY Multiple Columns
**Question:** List members sorted by membership type, then by last name.

```sql
SELECT first_name, last_name, membership_type 
FROM members 
ORDER BY membership_type, last_name;
```

**Result:** Returns members sorted by type, then alphabetically.

---

#### Query 29: ORDER BY with WHERE
**Question:** List active members sorted by membership date.

```sql
SELECT first_name, last_name, membership_date 
FROM members 
WHERE status = 'ACTIVE' 
ORDER BY membership_date DESC;
```

**Result:** Returns active members sorted by most recent membership.

---

#### Query 30: ORDER BY Calculated Column
**Question:** List books sorted by total inventory value.

```sql
SELECT title, price, total_copies, 
       (price * total_copies) AS inventory_value
FROM books
ORDER BY inventory_value DESC;
```

**Result:** Returns books sorted by total value.

---

#### Query 31: ORDER BY with Aggregate
**Question:** List members by number of books borrowed (most to least).

```sql
SELECT m.first_name, m.last_name, COUNT(b.borrow_id) AS books_borrowed
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name
ORDER BY books_borrowed DESC;
```

**Result:** Returns members sorted by borrowing activity.

---

#### Query 32: ORDER BY String Length
**Question:** List authors ordered by name length (longest first).

```sql
SELECT author_name, LENGTH(author_name) AS name_length
FROM authors
ORDER BY name_length DESC;
```

**Result:** Returns authors sorted by name length.

---

#### Query 33: ORDER BY with CASE
**Question:** List members with priority ordering (PREMIUM first, then STUDENT, then STANDARD).

```sql
SELECT first_name, last_name, membership_type
FROM members
ORDER BY 
    CASE membership_type
        WHEN 'PREMIUM' THEN 1
        WHEN 'STUDENT' THEN 2
        WHEN 'STANDARD' THEN 3
    END;
```

**Result:** Returns members with custom priority ordering.

---

#### Query 34: ORDER BY with NULLS Handling
**Question:** List borrowings ordered by return date (unreturned items last).

```sql
SELECT borrow_id, member_id, book_id, borrow_date, return_date
FROM borrowing
ORDER BY 
    CASE WHEN return_date IS NULL THEN 1 ELSE 0 END,
    return_date DESC;
```

**Result:** Returns borrowings with returned items first, ordered by return date.

---

#### Query 35: ORDER BY with LIMIT and OFFSET
**Question:** Get the 6th to 10th most expensive books.

```sql
SELECT title, price FROM books 
ORDER BY price DESC 
LIMIT 5 OFFSET 5;
```

**Result:** Returns books ranked 6-10 by price.

---

### 4. JOIN Operations (36-50)

#### Query 36: INNER JOIN (Two Tables)
**Question:** Get book titles with their author names.

```sql
SELECT b.title, a.author_name
FROM books b
INNER JOIN authors a ON b.author_id = a.author_id;
```

**Result:** Returns books with their authors.

---

#### Query 37: Multiple INNER JOINs
**Question:** Get book details with author, publisher, and category information.

```sql
SELECT 
    b.title,
    a.author_name,
    p.publisher_name,
    c.category_name,
    b.price
FROM books b
INNER JOIN authors a ON b.author_id = a.author_id
INNER JOIN publishers p ON b.publisher_id = p.publisher_id
INNER JOIN categories c ON b.category_id = c.category_id;
```

**Result:** Returns complete book information.

---

#### Query 38: LEFT JOIN
**Question:** List all categories and count of books (including categories with no books).

```sql
SELECT c.category_name, COUNT(b.book_id) AS book_count
FROM categories c
LEFT JOIN books b ON c.category_id = b.category_id
GROUP BY c.category_id, c.category_name
ORDER BY book_count DESC;
```

**Result:** Returns all categories with their book counts, including zero counts.

---

#### Query 39: RIGHT JOIN
**Question:** List all books and their reviews (showing books without reviews).

```sql
SELECT b.title, br.rating, br.review_text, br.review_date
FROM book_reviews br
RIGHT JOIN books b ON br.book_id = b.book_id;
```

**Result:** Returns all books, with review info where available.

---

#### Query 40: FULL OUTER JOIN
**Question:** List all members and borrowings (including members who never borrowed).

```sql
SELECT m.first_name, m.last_name, b.borrow_date, bk.title
FROM members m
FULL OUTER JOIN borrowing b ON m.member_id = b.member_id
LEFT JOIN books bk ON b.book_id = bk.book_id;
```

**Result:** Returns all members and all borrowings.

---

#### Query 41: CROSS JOIN
**Question:** Generate all possible combinations of membership types and categories.

```sql
SELECT DISTINCT m.membership_type, c.category_name
FROM members m
CROSS JOIN categories c
ORDER BY m.membership_type, c.category_name
LIMIT 15;
```

**Result:** Returns Cartesian product (limited to 15 rows).

---

#### Query 42: SELF JOIN
**Question:** Find books by the same author.

```sql
SELECT 
    b1.title AS book1,
    b2.title AS book2,
    a.author_name
FROM books b1
JOIN books b2 ON b1.author_id = b2.author_id AND b1.book_id < b2.book_id
JOIN authors a ON b1.author_id = a.author_id
ORDER BY a.author_name;
```

**Result:** Returns pairs of books by the same author.

---

#### Query 43: JOIN with Aggregates
**Question:** Find the total number of books borrowed by each member.

```sql
SELECT 
    m.first_name,
    m.last_name,
    m.membership_type,
    COUNT(b.borrow_id) AS books_borrowed
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name, m.membership_type
ORDER BY books_borrowed DESC;
```

**Result:** Returns members with their borrow counts.

---

#### Query 44: JOIN with WHERE Clause
**Question:** Find all overdue books with borrower information.

```sql
SELECT 
    m.first_name,
    m.last_name,
    m.phone,
    bk.title,
    b.due_date,
    CURRENT_DATE - b.due_date AS days_overdue
FROM borrowing b
JOIN members m ON b.member_id = m.member_id
JOIN books bk ON b.book_id = bk.book_id
WHERE b.status = 'OVERDUE' AND b.return_date IS NULL;
```

**Result:** Returns overdue borrowings with days overdue.

---

#### Query 45: JOIN with HAVING
**Question:** Find authors with more than 1 book in the library.

```sql
SELECT a.author_name, COUNT(b.book_id) AS book_count
FROM authors a
JOIN books b ON a.author_id = b.author_id
GROUP BY a.author_id, a.author_name
HAVING COUNT(b.book_id) > 1;
```

**Result:** Returns prolific authors.

---

#### Query 46: Complex JOIN Query
**Question:** Get borrowing history with member, book, and author details.

```sql
SELECT 
    m.first_name || ' ' || m.last_name AS member_name,
    bk.title,
    a.author_name,
    br.borrow_date,
    br.due_date,
    br.return_date,
    br.status
FROM borrowing br
JOIN members m ON br.member_id = m.member_id
JOIN books bk ON br.book_id = bk.book_id
JOIN authors a ON bk.author_id = a.author_id
ORDER BY br.borrow_date DESC;
```

**Result:** Returns complete borrowing history.

---

#### Query 47: JOIN with Subquery
**Question:** Find members who have borrowed books by J.K. Rowling.

```sql
SELECT DISTINCT m.first_name, m.last_name, m.email
FROM members m
JOIN borrowing br ON m.member_id = br.member_id
JOIN books b ON br.book_id = b.book_id
JOIN authors a ON b.author_id = a.author_id
WHERE a.author_name = 'J.K. Rowling';
```

**Result:** Returns members who borrowed Harry Potter books.

---

#### Query 48: Multiple LEFT JOINs
**Question:** Get book statistics including borrowing and review counts.

```sql
SELECT 
    b.title,
    b.copies_available,
    COUNT(DISTINCT br.borrow_id) AS times_borrowed,
    COUNT(DISTINCT r.review_id) AS review_count,
    AVG(r.rating) AS avg_rating
FROM books b
LEFT JOIN borrowing br ON b.book_id = br.book_id
LEFT JOIN book_reviews r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title, b.copies_available
ORDER BY times_borrowed DESC;
```

**Result:** Returns comprehensive book statistics.

---

#### Query 49: JOIN with Date Calculations
**Question:** Find members and their most recent borrowing activity.

```sql
SELECT 
    m.first_name,
    m.last_name,
    MAX(b.borrow_date) AS last_borrow_date,
    CURRENT_DATE - MAX(b.borrow_date) AS days_since_last_borrow
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name
ORDER BY last_borrow_date DESC NULLS LAST;
```

**Result:** Returns member activity timeline.

---

#### Query 50: Complex Multi-Table JOIN
**Question:** Find complete transaction details with all related information.

```sql
SELECT 
    m.first_name || ' ' || m.last_name AS member,
    m.membership_type,
    b.title AS book,
    a.author_name AS author,
    c.category_name AS category,
    br.borrow_date,
    br.due_date,
    br.return_date,
    COALESCE(f.fine_amount, 0) AS fine,
    f.payment_status
FROM borrowing br
JOIN members m ON br.member_id = m.member_id
JOIN books b ON br.book_id = b.book_id
JOIN authors a ON b.author_id = a.author_id
JOIN categories c ON b.category_id = c.category_id
LEFT JOIN fines f ON br.borrow_id = f.borrow_id
ORDER BY br.borrow_date DESC;
```

**Result:** Returns complete transaction records with all details.

---

### 5. GROUP BY and Aggregates (51-60)

#### Query 51: Simple GROUP BY with COUNT
**Question:** Count the number of books in each category.

```sql
SELECT c.category_name, COUNT(b.book_id) AS book_count
FROM categories c
LEFT JOIN books b ON c.category_id = b.category_id
GROUP BY c.category_id, c.category_name
ORDER BY book_count DESC;
```

**Result:** Returns category-wise book counts.

---

#### Query 52: GROUP BY with SUM
**Question:** Calculate total fines by member.

```sql
SELECT 
    m.first_name,
    m.last_name,
    SUM(f.fine_amount) AS total_fines
FROM members m
JOIN fines f ON m.member_id = f.member_id
GROUP BY m.member_id, m.first_name, m.last_name
ORDER BY total_fines DESC;
```

**Result:** Returns members with their total fines.

---

#### Query 53: GROUP BY with AVG
**Question:** Find average rating for each book that has reviews.

```sql
SELECT 
    b.title,
    COUNT(r.review_id) AS review_count,
    ROUND(AVG(r.rating), 2) AS avg_rating
FROM books b
JOIN book_reviews r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
ORDER BY avg_rating DESC;
```

**Result:** Returns books with their average ratings.

---

#### Query 54: GROUP BY with HAVING
**Question:** Find books that have been borrowed more than once.

```sql
SELECT 
    bk.title,
    COUNT(br.borrow_id) AS borrow_count
FROM books bk
JOIN borrowing br ON bk.book_id = br.book_id
GROUP BY bk.book_id, bk.title
HAVING COUNT(br.borrow_id) > 1
ORDER BY borrow_count DESC;
```

**Result:** Returns frequently borrowed books.

---

#### Query 55: GROUP BY Multiple Columns
**Question:** Count books by category and publisher.

```sql
SELECT 
    c.category_name,
    p.publisher_name,
    COUNT(b.book_id) AS book_count
FROM books b
JOIN categories c ON b.category_id = c.category_id
JOIN publishers p ON b.publisher_id = p.publisher_id
GROUP BY c.category_name, p.publisher_name
ORDER BY c.category_name, book_count DESC;
```

**Result:** Returns books grouped by category and publisher.

---

#### Query 56: GROUP BY with MIN and MAX
**Question:** Find the oldest and newest book by each author.

```sql
SELECT 
    a.author_name,
    MIN(b.publication_year) AS earliest_book,
    MAX(b.publication_year) AS latest_book,
    MAX(b.publication_year) - MIN(b.publication_year) AS years_span
FROM authors a
JOIN books b ON a.author_id = b.author_id
GROUP BY a.author_id, a.author_name
ORDER BY years_span DESC;
```

**Result:** Returns author publication span.

---

#### Query 57: GROUP BY with Complex Aggregates
**Question:** Calculate library performance metrics by membership type.

```sql
SELECT 
    m.membership_type,
    COUNT(DISTINCT m.member_id) AS member_count,
    COUNT(br.borrow_id) AS total_borrows,
    ROUND(COUNT(br.borrow_id)::NUMERIC / COUNT(DISTINCT m.member_id), 2) AS avg_borrows_per_member
FROM members m
LEFT JOIN borrowing br ON m.member_id = br.member_id
GROUP BY m.membership_type
ORDER BY avg_borrows_per_member DESC;
```

**Result:** Returns borrowing statistics by membership type.

---

#### Query 58: GROUP BY with Conditional Aggregation
**Question:** Count borrowed, returned, and overdue books for each member.

```sql
SELECT 
    m.first_name,
    m.last_name,
    COUNT(CASE WHEN br.status = 'BORROWED' THEN 1 END) AS currently_borrowed,
    COUNT(CASE WHEN br.status = 'RETURNED' THEN 1 END) AS returned,
    COUNT(CASE WHEN br.status = 'OVERDUE' THEN 1 END) AS overdue
FROM members m
LEFT JOIN borrowing br ON m.member_id = br.member_id
GROUP BY m.member_id, m.first_name, m.last_name
HAVING COUNT(br.borrow_id) > 0
ORDER BY overdue DESC, currently_borrowed DESC;
```

**Result:** Returns member borrowing status breakdown.

---

#### Query 59: GROUP BY with Date Functions
**Question:** Count borrowing by month in 2024.

```sql
SELECT 
    TO_CHAR(borrow_date, 'YYYY-MM') AS month,
    COUNT(*) AS borrow_count,
    COUNT(DISTINCT member_id) AS unique_borrowers
FROM borrowing
WHERE EXTRACT(YEAR FROM borrow_date) = 2024
GROUP BY TO_CHAR(borrow_date, 'YYYY-MM')
ORDER BY month;
```

**Result:** Returns monthly borrowing statistics for 2024.

---

#### Query 60: GROUP BY with String Aggregation
**Question:** List all books by each author (comma-separated).

```sql
SELECT 
    a.author_name,
    COUNT(b.book_id) AS book_count,
    STRING_AGG(b.title, ', ' ORDER BY b.publication_year) AS books
FROM authors a
JOIN books b ON a.author_id = b.author_id
GROUP BY a.author_id, a.author_name
ORDER BY book_count DESC;
```

**Result:** Returns authors with their complete book list.

---

### 6. Subqueries (61-70)

#### Query 61: Subquery in WHERE Clause
**Question:** Find books more expensive than the average book price.

```sql
SELECT title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books)
ORDER BY price DESC;
```

**Result:** Returns books priced above average.

---

#### Query 62: Subquery with IN
**Question:** Find members who have pending reservations.

```sql
SELECT first_name, last_name, email
FROM members
WHERE member_id IN (
    SELECT member_id 
    FROM reservations 
    WHERE status = 'PENDING'
);
```

**Result:** Returns members with pending reservations.

---

#### Query 63: Subquery with NOT IN
**Question:** Find books that have never been reviewed.

```sql
SELECT title, publication_year
FROM books
WHERE book_id NOT IN (
    SELECT DISTINCT book_id 
    FROM book_reviews
);
```

**Result:** Returns books without reviews.

---

#### Query 64: Correlated Subquery
**Question:** Find books that cost more than the average price in their category.

```sql
SELECT b1.title, b1.price, c.category_name
FROM books b1
JOIN categories c ON b1.category_id = c.category_id
WHERE b1.price > (
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.category_id = b1.category_id
)
ORDER BY c.category_name, b1.price DESC;
```

**Result:** Returns above-average priced books by category.

---

#### Query 65: Subquery in SELECT Clause
**Question:** Show each member with their total number of borrowings.

```sql
SELECT 
    m.first_name,
    m.last_name,
    (SELECT COUNT(*) 
     FROM borrowing b 
     WHERE b.member_id = m.member_id) AS total_borrowings,
    m.membership_type
FROM members m
ORDER BY total_borrowings DESC;
```

**Result:** Returns members with borrowing counts.

---

#### Query 66: Subquery with EXISTS
**Question:** Find members who have borrowed at least one book.

```sql
SELECT first_name, last_name, email
FROM members m
WHERE EXISTS (
    SELECT 1 
    FROM borrowing b 
    WHERE b.member_id = m.member_id
);
```

**Result:** Returns members who have borrowing history.

---

#### Query 67: Subquery with NOT EXISTS
**Question:** Find books that are available but have never been borrowed.

```sql
SELECT title, copies_available, price
FROM books b
WHERE copies_available > 0
  AND NOT EXISTS (
      SELECT 1 
      FROM borrowing br 
      WHERE br.book_id = b.book_id
  );
```

**Result:** Returns never-borrowed available books.

---

#### Query 68: Nested Subquery
**Question:** Find authors whose books have been borrowed by premium members.

```sql
SELECT DISTINCT author_name, country
FROM authors
WHERE author_id IN (
    SELECT author_id
    FROM books
    WHERE book_id IN (
        SELECT book_id
        FROM borrowing
        WHERE member_id IN (
            SELECT member_id
            FROM members
            WHERE membership_type = 'PREMIUM'
        )
    )
);
```

**Result:** Returns authors popular with premium members.

---

#### Query 69: Subquery with ALL
**Question:** Find books more expensive than all books in the Children category.

```sql
SELECT b.title, b.price, c.category_name
FROM books b
JOIN categories c ON b.category_id = c.category_id
WHERE b.price > ALL (
    SELECT b2.price
    FROM books b2
    JOIN categories c2 ON b2.category_id = c2.category_id
    WHERE c2.category_name = 'Children'
);
```

**Result:** Returns books more expensive than any children's book.

---

#### Query 70: Subquery with ANY
**Question:** Find books cheaper than any Fiction book.

```sql
SELECT b.title, b.price, c.category_name
FROM books b
JOIN categories c ON b.category_id = c.category_id
WHERE b.price < ANY (
    SELECT b2.price
    FROM books b2
    JOIN categories c2 ON b2.category_id = c2.category_id
    WHERE c2.category_name = 'Fiction'
)
ORDER BY b.price;
```

**Result:** Returns books cheaper than at least one fiction book.

---

### 7. Advanced Queries (71-80)

#### Query 71: UNION
**Question:** Get a combined list of all people (members and staff) with their emails.

```sql
SELECT first_name, last_name, email, 'Member' AS person_type
FROM members
UNION
SELECT first_name, last_name, email, 'Staff' AS person_type
FROM staff
ORDER BY last_name;
```

**Result:** Returns unified list of all people in the system.

---

#### Query 72: UNION ALL
**Question:** Get all borrowing and reservation dates for a complete activity log.

```sql
SELECT member_id, 'Borrow' AS activity_type, borrow_date AS activity_date
FROM borrowing
UNION ALL
SELECT member_id, 'Reservation' AS activity_type, reservation_date AS activity_date
FROM reservations
ORDER BY activity_date DESC;
```

**Result:** Returns complete activity timeline.

---

#### Query 73: CASE Statement
**Question:** Categorize books by price range.

```sql
SELECT 
    title,
    price,
    CASE 
        WHEN price < 12 THEN 'Budget'
        WHEN price BETWEEN 12 AND 18 THEN 'Standard'
        WHEN price > 18 THEN 'Premium'
    END AS price_category
FROM books
ORDER BY price;
```

**Result:** Returns books with price categories.

---

#### Query 74: Complex CASE with Multiple Conditions
**Question:** Assign borrower status based on their activity.

```sql
SELECT 
    m.first_name,
    m.last_name,
    COUNT(b.borrow_id) AS total_borrows,
    SUM(CASE WHEN b.status = 'OVERDUE' THEN 1 ELSE 0 END) AS overdue_count,
    CASE 
        WHEN COUNT(b.borrow_id) = 0 THEN 'Inactive'
        WHEN SUM(CASE WHEN b.status = 'OVERDUE' THEN 1 ELSE 0 END) > 0 THEN 'At Risk'
        WHEN COUNT(b.borrow_id) >= 3 THEN 'Active Reader'
        ELSE 'Occasional Reader'
    END AS borrower_status
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name;
```

**Result:** Returns member classification based on borrowing behavior.

---

#### Query 75: Common Table Expression (CTE)
**Question:** Find popular books using CTE.

```sql
WITH popular_books AS (
    SELECT 
        b.book_id,
        b.title,
        COUNT(br.borrow_id) AS borrow_count
    FROM books b
    LEFT JOIN borrowing br ON b.book_id = br.book_id
    GROUP BY b.book_id, b.title
)
SELECT 
    title,
    borrow_count,
    CASE 
        WHEN borrow_count >= 2 THEN 'Very Popular'
        WHEN borrow_count = 1 THEN 'Moderate'
        ELSE 'Not Borrowed'
    END AS popularity
FROM popular_books
ORDER BY borrow_count DESC;
```

**Result:** Returns books with popularity ratings.

---

#### Query 76: Multiple CTEs
**Question:** Calculate member engagement score.

```sql
WITH member_borrowings AS (
    SELECT 
        member_id,
        COUNT(*) AS total_borrows,
        COUNT(CASE WHEN return_date IS NOT NULL THEN 1 END) AS returned_count
    FROM borrowing
    GROUP BY member_id
),
member_fines AS (
    SELECT 
        member_id,
        COALESCE(SUM(fine_amount), 0) AS total_fines
    FROM fines
    GROUP BY member_id
)
SELECT 
    m.first_name,
    m.last_name,
    COALESCE(mb.total_borrows, 0) AS borrows,
    COALESCE(mb.returned_count, 0) AS returns,
    COALESCE(mf.total_fines, 0) AS fines,
    CASE 
        WHEN COALESCE(mb.total_borrows, 0) = 0 THEN 0
        ELSE ROUND((COALESCE(mb.returned_count, 0)::NUMERIC / mb.total_borrows * 100), 2)
    END AS return_rate
FROM members m
LEFT JOIN member_borrowings mb ON m.member_id = mb.member_id
LEFT JOIN member_fines mf ON m.member_id = mf.member_id
ORDER BY borrows DESC;
```

**Result:** Returns comprehensive member engagement metrics.

---

#### Query 77: Recursive CTE (Hierarchical Query)
**Question:** Generate a series of dates for the last 7 days of borrowing activity.

```sql
WITH RECURSIVE date_series AS (
    SELECT CURRENT_DATE - INTERVAL '6 days' AS date
    UNION ALL
    SELECT date + INTERVAL '1 day'
    FROM date_series
    WHERE date < CURRENT_DATE
)
SELECT 
    ds.date,
    COUNT(b.borrow_id) AS borrows
FROM date_series ds
LEFT JOIN borrowing b ON DATE(b.borrow_date) = ds.date
GROUP BY ds.date
ORDER BY ds.date;
```

**Result:** Returns daily borrowing activity for the last week.

---

#### Query 78: COALESCE and NULL Handling
**Question:** Get complete member contact information with fallbacks.

```sql
SELECT 
    first_name,
    last_name,
    COALESCE(email, 'No email provided') AS email,
    COALESCE(phone, 'No phone provided') AS phone,
    COALESCE(address, 'No address on file') AS address,
    COALESCE(
        (SELECT COUNT(*) FROM borrowing WHERE member_id = members.member_id),
        0
    ) AS total_borrowings
FROM members;
```

**Result:** Returns member information with fallback values for NULLs.

---

#### Query 79: PIVOT-like Query (Cross Tabulation)
**Question:** Show borrowing count by membership type and book category.

```sql
SELECT 
    m.membership_type,
    COUNT(CASE WHEN c.category_name = 'Fiction' THEN 1 END) AS fiction,
    COUNT(CASE WHEN c.category_name = 'Fantasy' THEN 1 END) AS fantasy,
    COUNT(CASE WHEN c.category_name = 'Mystery' THEN 1 END) AS mystery,
    COUNT(CASE WHEN c.category_name = 'Science Fiction' THEN 1 END) AS sci_fi,
    COUNT(*) AS total
FROM borrowing br
JOIN members m ON br.member_id = m.member_id
JOIN books b ON br.book_id = b.book_id
JOIN categories c ON b.category_id = c.category_id
GROUP BY m.membership_type
ORDER BY total DESC;
```

**Result:** Returns cross-tabulated borrowing data.

---

#### Query 80: Date Range Analysis
**Question:** Analyze borrowing patterns over different time periods.

```sql
SELECT 
    CASE 
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '7 days' THEN 'Last 7 days'
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '30 days' THEN 'Last 30 days'
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '90 days' THEN 'Last 90 days'
        ELSE 'Older'
    END AS time_period,
    COUNT(*) AS borrow_count,
    COUNT(DISTINCT member_id) AS unique_members,
    COUNT(DISTINCT book_id) AS unique_books
FROM borrowing
GROUP BY 
    CASE 
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '7 days' THEN 'Last 7 days'
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '30 days' THEN 'Last 30 days'
        WHEN borrow_date >= CURRENT_DATE - INTERVAL '90 days' THEN 'Last 90 days'
        ELSE 'Older'
    END
ORDER BY 
    CASE 
        WHEN time_period = 'Last 7 days' THEN 1
        WHEN time_period = 'Last 30 days' THEN 2
        WHEN time_period = 'Last 90 days' THEN 3
        ELSE 4
    END;
```

**Result:** Returns borrowing trends over time periods.

---

### 8. Window Functions (81-90)

#### Query 81: ROW_NUMBER()
**Question:** Rank books by price within each category.

```sql
SELECT 
    c.category_name,
    b.title,
    b.price,
    ROW_NUMBER() OVER (PARTITION BY c.category_id ORDER BY b.price DESC) AS price_rank
FROM books b
JOIN categories c ON b.category_id = c.category_id
ORDER BY c.category_name, price_rank;
```

**Result:** Returns books ranked by price within their category.

---

#### Query 82: RANK()
**Question:** Rank members by number of books borrowed (with ties).

```sql
SELECT 
    m.first_name,
    m.last_name,
    COUNT(b.borrow_id) AS books_borrowed,
    RANK() OVER (ORDER BY COUNT(b.borrow_id) DESC) AS rank
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name
ORDER BY rank;
```

**Result:** Returns members ranked by borrowing activity.

---

#### Query 83: DENSE_RANK()
**Question:** Dense rank books by average rating.

```sql
SELECT 
    b.title,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(r.review_id) AS review_count,
    DENSE_RANK() OVER (ORDER BY AVG(r.rating) DESC) AS rating_rank
FROM books b
JOIN book_reviews r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
ORDER BY rating_rank;
```

**Result:** Returns books with dense ranking by rating.

---

#### Query 84: NTILE()
**Question:** Divide books into 4 price quartiles.

```sql
SELECT 
    title,
    price,
    NTILE(4) OVER (ORDER BY price) AS price_quartile
FROM books
ORDER BY price;
```

**Result:** Returns books divided into price quartiles.

---

#### Query 85: LAG() and LEAD()
**Question:** Compare each book's price with the previous and next book.

```sql
SELECT 
    title,
    price,
    LAG(price) OVER (ORDER BY price) AS previous_price,
    LEAD(price) OVER (ORDER BY price) AS next_price,
    price - LAG(price) OVER (ORDER BY price) AS price_increase
FROM books
ORDER BY price;
```

**Result:** Returns books with price comparisons to adjacent books.

---

#### Query 86: FIRST_VALUE() and LAST_VALUE()
**Question:** Show each borrowing with the first and last borrowed book.

```sql
SELECT 
    m.first_name,
    m.last_name,
    bk.title,
    br.borrow_date,
    FIRST_VALUE(bk.title) OVER (
        PARTITION BY m.member_id 
        ORDER BY br.borrow_date
    ) AS first_borrowed,
    LAST_VALUE(bk.title) OVER (
        PARTITION BY m.member_id 
        ORDER BY br.borrow_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS last_borrowed
FROM borrowing br
JOIN members m ON br.member_id = m.member_id
JOIN books bk ON br.book_id = bk.book_id
ORDER BY m.member_id, br.borrow_date;
```

**Result:** Returns borrowing history with first and last books per member.

---

#### Query 87: Running Total with SUM() OVER()
**Question:** Calculate running total of fines for each member.

```sql
SELECT 
    m.first_name,
    m.last_name,
    f.fine_date,
    f.fine_amount,
    SUM(f.fine_amount) OVER (
        PARTITION BY m.member_id 
        ORDER BY f.fine_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM fines f
JOIN members m ON f.member_id = m.member_id
ORDER BY m.member_id, f.fine_date;
```

**Result:** Returns cumulative fine amounts per member.

---

#### Query 88: Moving Average
**Question:** Calculate 3-day moving average of borrowings.

```sql
WITH daily_borrows AS (
    SELECT 
        DATE(borrow_date) AS borrow_day,
        COUNT(*) AS borrow_count
    FROM borrowing
    GROUP BY DATE(borrow_date)
)
SELECT 
    borrow_day,
    borrow_count,
    AVG(borrow_count) OVER (
        ORDER BY borrow_day
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3day
FROM daily_borrows
ORDER BY borrow_day;
```

**Result:** Returns daily borrowings with 3-day moving average.

---

#### Query 89: PERCENT_RANK()
**Question:** Calculate percentile rank of books by price.

```sql
SELECT 
    title,
    price,
    ROUND(PERCENT_RANK() OVER (ORDER BY price) * 100, 2) AS price_percentile
FROM books
ORDER BY price;
```

**Result:** Returns books with their price percentile.

---

#### Query 90: Window Function with PARTITION BY Multiple Columns
**Question:** Rank borrowings within each member and year.

```sql
SELECT 
    m.first_name,
    m.last_name,
    EXTRACT(YEAR FROM br.borrow_date) AS year,
    bk.title,
    br.borrow_date,
    ROW_NUMBER() OVER (
        PARTITION BY br.member_id, EXTRACT(YEAR FROM br.borrow_date)
        ORDER BY br.borrow_date
    ) AS borrow_sequence
FROM borrowing br
JOIN members m ON br.member_id = m.member_id
JOIN books bk ON br.book_id = bk.book_id
ORDER BY m.member_id, year, borrow_sequence;
```

**Result:** Returns borrowings numbered sequentially per member per year.

---

### 9. Complex Real-World Scenarios (91-100)

#### Query 91: Find Members at Risk of Account Suspension
**Question:** Identify members with overdue books and unpaid fines exceeding $50.

```sql
SELECT 
    m.member_id,
    m.first_name,
    m.last_name,
    m.email,
    m.phone,
    COUNT(CASE WHEN br.status = 'OVERDUE' THEN 1 END) AS overdue_books,
    COALESCE(SUM(f.fine_amount), 0) AS total_unpaid_fines,
    STRING_AGG(bk.title, ', ') AS overdue_titles
FROM members m
LEFT JOIN borrowing br ON m.member_id = br.member_id AND br.status = 'OVERDUE'
LEFT JOIN books bk ON br.book_id = bk.book_id
LEFT JOIN fines f ON m.member_id = f.member_id AND f.payment_status = 'UNPAID'
GROUP BY m.member_id, m.first_name, m.last_name, m.email, m.phone
HAVING COUNT(CASE WHEN br.status = 'OVERDUE' THEN 1 END) > 0
    OR COALESCE(SUM(f.fine_amount), 0) > 50
ORDER BY total_unpaid_fines DESC, overdue_books DESC;
```

**Result:** Returns members requiring intervention.

---

#### Query 92: Book Recommendation System
**Question:** Recommend books to a member based on their reading history and similar members.

```sql
WITH member_categories AS (
    SELECT 
        br.member_id,
        b.category_id,
        COUNT(*) AS books_read
    FROM borrowing br
    JOIN books b ON br.book_id = b.book_id
    WHERE br.member_id = 1  -- Target member
    GROUP BY br.member_id, b.category_id
),
similar_members AS (
    SELECT 
        br.member_id,
        COUNT(DISTINCT br.book_id) AS common_books
    FROM borrowing br
    JOIN books b ON br.book_id = b.book_id
    WHERE b.category_id IN (SELECT category_id FROM member_categories)
        AND br.member_id != 1
    GROUP BY br.member_id
    ORDER BY common_books DESC
    LIMIT 5
)
SELECT DISTINCT
    bk.title,
    a.author_name,
    c.category_name,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(DISTINCT br.member_id) AS borrowed_by_similar
FROM books bk
JOIN authors a ON bk.author_id = a.author_id
JOIN categories c ON bk.category_id = c.category_id
JOIN borrowing br ON bk.book_id = br.book_id
LEFT JOIN book_reviews r ON bk.book_id = r.book_id
WHERE br.member_id IN (SELECT member_id FROM similar_members)
    AND bk.book_id NOT IN (
        SELECT book_id FROM borrowing WHERE member_id = 1
    )
    AND bk.copies_available > 0
GROUP BY bk.book_id, bk.title, a.author_name, c.category_name
ORDER BY borrowed_by_similar DESC, avg_rating DESC NULLS LAST
LIMIT 5;
```

**Result:** Returns personalized book recommendations.

---

#### Query 93: Library Performance Dashboard
**Question:** Generate comprehensive library metrics for management dashboard.

```sql
WITH current_stats AS (
    SELECT 
        COUNT(DISTINCT m.member_id) AS total_members,
        COUNT(DISTINCT CASE WHEN m.status = 'ACTIVE' THEN m.member_id END) AS active_members,
        COUNT(DISTINCT b.book_id) AS total_books,
        SUM(b.total_copies) AS total_copies,
        SUM(b.copies_available) AS available_copies
    FROM members m
    CROSS JOIN books b
),
borrowing_stats AS (
    SELECT 
        COUNT(*) AS total_borrowings,
        COUNT(CASE WHEN status = 'BORROWED' THEN 1 END) AS currently_borrowed,
        COUNT(CASE WHEN status = 'OVERDUE' THEN 1 END) AS overdue,
        COUNT(CASE WHEN status = 'RETURNED' THEN 1 END) AS returned
    FROM borrowing
),
revenue_stats AS (
    SELECT 
        COALESCE(SUM(fine_amount), 0) AS total_fines,
        COALESCE(SUM(CASE WHEN payment_status = 'PAID' THEN fine_amount ELSE 0 END), 0) AS collected_fines,
        COALESCE(SUM(CASE WHEN payment_status = 'UNPAID' THEN fine_amount ELSE 0 END), 0) AS pending_fines
    FROM fines
)
SELECT 
    cs.total_members,
    cs.active_members,
    ROUND((cs.active_members::NUMERIC / cs.total_members * 100), 2) AS active_percentage,
    cs.total_books,
    cs.total_copies,
    cs.available_copies,
    ROUND(((cs.total_copies - cs.available_copies)::NUMERIC / cs.total_copies * 100), 2) AS utilization_rate,
    bs.total_borrowings,
    bs.currently_borrowed,
    bs.overdue,
    bs.returned,
    rs.total_fines,
    rs.collected_fines,
    rs.pending_fines
FROM current_stats cs
CROSS JOIN borrowing_stats bs
CROSS JOIN revenue_stats rs;
```

**Result:** Returns comprehensive library KPIs.

---

#### Query 94: Detect Fraudulent or Suspicious Activity
**Question:** Find unusual borrowing patterns that might indicate shared accounts.

```sql
WITH member_activity AS (
    SELECT 
        m.member_id,
        m.first_name,
        m.last_name,
        COUNT(DISTINCT DATE(br.borrow_date)) AS active_days,
        COUNT(br.borrow_id) AS total_borrows,
        MAX(br.borrow_date) - MIN(br.borrow_date) AS member_tenure_days,
        COUNT(DISTINCT br.book_id) AS unique_books,
        ROUND(COUNT(br.borrow_id)::NUMERIC / NULLIF(COUNT(DISTINCT DATE(br.borrow_date)), 0), 2) AS books_per_day
    FROM members m
    JOIN borrowing br ON m.member_id = br.member_id
    GROUP BY m.member_id, m.first_name, m.last_name
)
SELECT 
    member_id,
    first_name,
    last_name,
    total_borrows,
    active_days,
    unique_books,
    books_per_day,
    CASE 
        WHEN books_per_day > 3 THEN 'Multiple simultaneous borrows - possible sharing'
        WHEN unique_books < total_borrows * 0.3 THEN 'Repetitive borrowing - unusual pattern'
        WHEN total_borrows > 10 AND active_days < 5 THEN 'High volume in short time'
        ELSE 'Normal'
    END AS risk_flag
FROM member_activity
WHERE books_per_day > 2 
    OR (unique_books < total_borrows * 0.3 AND total_borrows > 5)
ORDER BY books_per_day DESC;
```

**Result:** Returns potentially suspicious accounts.

---

#### Query 95: Inventory Optimization Analysis
**Question:** Identify books to order more copies of or remove from inventory.

```sql
WITH book_metrics AS (
    SELECT 
        b.book_id,
        b.title,
        b.total_copies,
        b.copies_available,
        b.price,
        COUNT(br.borrow_id) AS borrow_count,
        COUNT(DISTINCT br.member_id) AS unique_borrowers,
        COALESCE(AVG(r.rating), 0) AS avg_rating,
        COUNT(res.reservation_id) AS pending_reservations,
        MAX(br.borrow_date) AS last_borrowed,
        CURRENT_DATE - MAX(br.borrow_date) AS days_since_last_borrow
    FROM books b
    LEFT JOIN borrowing br ON b.book_id = br.book_id
    LEFT JOIN book_reviews r ON b.book_id = r.book_id
    LEFT JOIN reservations res ON b.book_id = res.book_id AND res.status = 'PENDING'
    GROUP BY b.book_id, b.title, b.total_copies, b.copies_available, b.price
)
SELECT 
    title,
    total_copies,
    copies_available,
    borrow_count,
    unique_borrowers,
    avg_rating,
    pending_reservations,
    days_since_last_borrow,
    CASE 
        WHEN pending_reservations > 0 AND copies_available = 0 THEN 'HIGH PRIORITY: Order more copies'
        WHEN borrow_count > 5 AND copies_available = 0 THEN 'Order more copies'
        WHEN borrow_count = 0 AND days_since_last_borrow > 180 THEN 'Consider removal'
        WHEN borrow_count < 2 AND days_since_last_borrow > 90 THEN 'Low demand - monitor'
        WHEN avg_rating >= 4 AND copies_available < 2 THEN 'Popular - order more'
        ELSE 'Adequate inventory'
    END AS recommendation
FROM book_metrics
WHERE pending_reservations > 0 
    OR borrow_count = 0 
    OR (borrow_count > 5 AND copies_available = 0)
    OR (avg_rating >= 4 AND copies_available < 2)
ORDER BY 
    CASE 
        WHEN pending_reservations > 0 AND copies_available = 0 THEN 1
        WHEN borrow_count > 5 AND copies_available = 0 THEN 2
        WHEN avg_rating >= 4 AND copies_available < 2 THEN 3
        ELSE 4
    END,
    pending_reservations DESC;
```

**Result:** Returns actionable inventory recommendations.

---

#### Query 96: Member Segmentation and Lifetime Value
**Question:** Segment members by engagement and calculate their value.

```sql
WITH member_metrics AS (
    SELECT 
        m.member_id,
        m.first_name,
        m.last_name,
        m.membership_type,
        m.membership_date,
        CURRENT_DATE - m.membership_date AS membership_days,
        COUNT(DISTINCT br.borrow_id) AS total_borrows,
        COUNT(DISTINCT CASE WHEN br.borrow_date >= CURRENT_DATE - INTERVAL '30 days' THEN br.borrow_id END) AS recent_borrows,
        COALESCE(SUM(f.fine_amount), 0) AS lifetime_fines,
        COUNT(r.review_id) AS reviews_written,
        COALESCE(AVG(r.rating), 0) AS avg_rating_given
    FROM members m
    LEFT JOIN borrowing br ON m.member_id = br.member_id
    LEFT JOIN fines f ON m.member_id = f.member_id
    LEFT JOIN book_reviews r ON m.member_id = r.member_id
    GROUP BY m.member_id, m.first_name, m.last_name, m.membership_type, m.membership_date
)
SELECT 
    first_name,
    last_name,
    membership_type,
    membership_days,
    total_borrows,
    recent_borrows,
    lifetime_fines,
    reviews_written,
    ROUND(total_borrows::NUMERIC / NULLIF(membership_days, 0) * 30, 2) AS avg_borrows_per_month,
    CASE 
        WHEN recent_borrows >= 3 AND reviews_written > 0 THEN 'VIP - Highly Engaged'
        WHEN recent_borrows >= 2 THEN 'Active User'
        WHEN total_borrows > 5 AND recent_borrows = 0 THEN 'At Risk - Was Active'
        WHEN total_borrows <= 2 AND membership_days > 90 THEN 'Inactive - Needs Engagement'
        WHEN membership_days < 30 THEN 'New Member'
        ELSE 'Occasional User'
    END AS segment,
    ROUND((total_borrows * 5 + reviews_written * 10 - lifetime_fines * 0.5), 2) AS engagement_score
FROM member_metrics
ORDER BY engagement_score DESC;
```

**Result:** Returns member segmentation with engagement scores.

---

#### Query 97: Predictive Analysis - Late Return Probability
**Question:** Identify members likely to return books late based on historical patterns.

```sql
WITH member_history AS (
    SELECT 
        m.member_id,
        m.first_name,
        m.last_name,
        m.membership_type,
        COUNT(br.borrow_id) AS total_borrows,
        COUNT(CASE WHEN br.return_date > br.due_date THEN 1 END) AS late_returns,
        COUNT(CASE WHEN br.status = 'OVERDUE' THEN 1 END) AS current_overdue,
        AVG(CASE 
            WHEN br.return_date IS NOT NULL 
            THEN EXTRACT(DAY FROM (br.return_date - br.borrow_date))
            ELSE EXTRACT(DAY FROM (CURRENT_DATE - br.borrow_date))
        END) AS avg_borrow_duration,
        MAX(br.borrow_date) AS last_borrow_date
    FROM members m
    LEFT JOIN borrowing br ON m.member_id = br.member_id
    GROUP BY m.member_id, m.first_name, m.last_name, m.membership_type
    HAVING COUNT(br.borrow_id) > 0
)
SELECT 
    member_id,
    first_name,
    last_name,
    membership_type,
    total_borrows,
    late_returns,
    current_overdue,
    ROUND((late_returns::NUMERIC / NULLIF(total_borrows, 0) * 100), 2) AS late_return_rate,
    ROUND(avg_borrow_duration, 1) AS avg_days_borrowed,
    CASE 
        WHEN late_returns::NUMERIC / NULLIF(total_borrows, 0) > 0.5 THEN 'HIGH RISK'
        WHEN late_returns::NUMERIC / NULLIF(total_borrows, 0) > 0.25 THEN 'MEDIUM RISK'
        WHEN current_overdue > 0 THEN 'MEDIUM RISK'
        ELSE 'LOW RISK'
    END AS risk_category,
    CASE 
        WHEN late_returns::NUMERIC / NULLIF(total_borrows, 0) > 0.5 THEN 'Reduce loan period to 7 days'
        WHEN late_returns::NUMERIC / NULLIF(total_borrows, 0) > 0.25 THEN 'Send early reminder at 50% loan period'
        ELSE 'Standard loan terms'
    END AS recommendation
FROM member_history
WHERE total_borrows >= 3
ORDER BY late_return_rate DESC, current_overdue DESC;
```

**Result:** Returns risk assessment for late returns.

---

#### Query 98: Collection Development Report
**Question:** Analyze collection by category and identify gaps.

```sql
WITH category_stats AS (
    SELECT 
        c.category_id,
        c.category_name,
        COUNT(DISTINCT b.book_id) AS book_count,
        SUM(b.total_copies) AS total_copies,
        COUNT(DISTINCT b.author_id) AS author_diversity,
        AVG(b.price) AS avg_price,
        COUNT(DISTINCT br.borrow_id) AS total_borrows,
        COUNT(DISTINCT br.member_id) AS unique_borrowers,
        COALESCE(AVG(r.rating), 0) AS avg_rating
    FROM categories c
    LEFT JOIN books b ON c.category_id = b.category_id
    LEFT JOIN borrowing br ON b.book_id = br.book_id
    LEFT JOIN book_reviews r ON b.book_id = r.book_id
    GROUP BY c.category_id, c.category_name
),
category_rankings AS (
    SELECT 
        *,
        RANK() OVER (ORDER BY total_borrows DESC) AS demand_rank,
        RANK() OVER (ORDER BY book_count DESC) AS supply_rank
    FROM category_stats
)
SELECT 
    category_name,
    book_count,
    total_copies,
    author_diversity,
    ROUND(avg_price, 2) AS avg_book_price,
    total_borrows,
    unique_borrowers,
    ROUND(avg_rating, 2) AS category_rating,
    demand_rank,
    supply_rank,
    CASE 
        WHEN demand_rank < supply_rank AND total_borrows > 0 THEN 'High Demand - Expand Collection'
        WHEN book_count = 0 THEN 'Missing Category - Start Collection'
        WHEN book_count < 5 THEN 'Underdeveloped - Add More Books'
        WHEN total_borrows = 0 AND book_count > 5 THEN 'Low Interest - Review Collection'
        WHEN avg_rating >= 4 THEN 'High Quality - Maintain Focus'
        ELSE 'Adequate'
    END AS development_priority
FROM category_rankings
ORDER BY 
    CASE 
        WHEN book_count = 0 THEN 1
        WHEN demand_rank < supply_rank AND total_borrows > 0 THEN 2
        WHEN book_count < 5 THEN 3
        ELSE 4
    END,
    total_borrows DESC;
```

**Result:** Returns strategic collection development insights.

---

#### Query 99: Peak Hours and Staffing Analysis
**Question:** Analyze borrowing patterns by time to optimize staffing.

```sql
WITH hourly_activity AS (
    SELECT 
        EXTRACT(HOUR FROM borrow_date) AS borrow_hour,
        EXTRACT(DOW FROM borrow_date) AS day_of_week,
        CASE 
            WHEN EXTRACT(DOW FROM borrow_date) IN (0, 6) THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type,
        COUNT(*) AS borrow_count,
        COUNT(DISTINCT member_id) AS unique_members
    FROM borrowing
    GROUP BY EXTRACT(HOUR FROM borrow_date), EXTRACT(DOW FROM borrow_date)
)
SELECT 
    borrow_hour AS hour,
    day_type,
    SUM(borrow_count) AS total_borrows,
    SUM(unique_members) AS total_unique_visitors,
    ROUND(AVG(borrow_count), 2) AS avg_borrows,
    CASE 
        WHEN SUM(borrow_count) > (SELECT AVG(borrow_count) * 1.5 FROM hourly_activity) THEN 'PEAK - Full Staff'
        WHEN SUM(borrow_count) > (SELECT AVG(borrow_count) FROM hourly_activity) THEN 'BUSY - Normal Staff'
        ELSE 'QUIET - Reduced Staff'
    END AS staffing_recommendation
FROM hourly_activity
GROUP BY borrow_hour, day_type
ORDER BY day_type, borrow_hour;
```

**Result:** Returns staffing optimization recommendations.

---

#### Query 100: Comprehensive Library Health Score
**Question:** Calculate an overall health score for the library system.

```sql
WITH health_metrics AS (
    SELECT 
        -- Collection Health (30%)
        (COUNT(DISTINCT b.book_id)::NUMERIC / 100) * 30 AS collection_score,
        
        -- Member Engagement (25%)
        (COUNT(DISTINCT CASE WHEN br.borrow_date >= CURRENT_DATE - INTERVAL '30 days' 
               THEN br.member_id END)::NUMERIC / COUNT(DISTINCT m.member_id) * 100 * 0.25) AS engagement_score,
        
        -- Circulation Rate (20%)
        ((COUNT(br.borrow_id)::NUMERIC / NULLIF(SUM(b.total_copies), 0)) * 100 * 0.2) AS circulation_score,
        
        -- Financial Health (15%)
        (SUM(CASE WHEN f.payment_status = 'PAID' THEN f.fine_amount ELSE 0 END)::NUMERIC / 
         NULLIF(SUM(f.fine_amount), 0) * 100 * 0.15) AS financial_score,
        
        -- Member Satisfaction (10%)
        (AVG(r.rating) / 5 * 100 * 0.1) AS satisfaction_score
        
    FROM books b
    CROSS JOIN members m
    LEFT JOIN borrowing br ON b.book_id = br.book_id OR br.member_id = m.member_id
    LEFT JOIN fines f ON m.member_id = f.member_id
    LEFT JOIN book_reviews r ON b.book_id = r.book_id
),
detailed_metrics AS (
    SELECT 
        COUNT(DISTINCT b.book_id) AS total_books,
        COUNT(DISTINCT m.member_id) AS total_members,
        COUNT(DISTINCT CASE WHEN m.status = 'ACTIVE' THEN m.member_id END) AS active_members,
        COUNT(br.borrow_id) AS total_circulations,
        COUNT(CASE WHEN br.status = 'OVERDUE' THEN 1 END) AS overdue_items,
        ROUND(AVG(r.rating), 2) AS avg_rating
    FROM books b
    CROSS JOIN members m
    LEFT JOIN borrowing br ON TRUE
    LEFT JOIN book_reviews r ON TRUE
)
SELECT 
    dm.total_books,
    dm.total_members,
    dm.active_members,
    dm.total_circulations,
    dm.overdue_items,
    dm.avg_rating,
    ROUND(hm.collection_score + hm.engagement_score + hm.circulation_score + 
          COALESCE(hm.financial_score, 0) + COALESCE(hm.satisfaction_score, 0), 2) AS overall_health_score,
    CASE 
        WHEN (hm.collection_score + hm.engagement_score + hm.circulation_score + 
              COALESCE(hm.financial_score, 0) + COALESCE(hm.satisfaction_score, 0)) >= 80 THEN 'EXCELLENT'
        WHEN (hm.collection_score + hm.engagement_score + hm.circulation_score + 
              COALESCE(hm.financial_score, 0) + COALESCE(hm.satisfaction_score, 0)) >= 60 THEN 'GOOD'
        WHEN (hm.collection_score + hm.engagement_score + hm.circulation_score + 
              COALESCE(hm.financial_score, 0) + COALESCE(hm.satisfaction_score, 0)) >= 40 THEN 'FAIR'
        ELSE 'NEEDS IMPROVEMENT'
    END AS health_status,
    'Collection: ' || ROUND(hm.collection_score, 1) || '%, ' ||
    'Engagement: ' || ROUND(hm.engagement_score, 1) || '%, ' ||
    'Circulation: ' || ROUND(hm.circulation_score, 1) || '%, ' ||
    'Financial: ' || ROUND(COALESCE(hm.financial_score, 0), 1) || '%, ' ||
    'Satisfaction: ' || ROUND(COALESCE(hm.satisfaction_score, 0), 1) || '%' AS score_breakdown
FROM health_metrics hm
CROSS JOIN detailed_metrics dm;
```

**Result:** Returns comprehensive library system health assessment.

---

## Summary

This document covers **100 essential SQL queries** organized into 9 major categories:

1. **Basic SELECT Queries (1-10)**: Fundamentals of data retrieval
2. **WHERE Clause and Filtering (11-25)**: Data filtering techniques
3. **ORDER BY and Sorting (26-35)**: Result ordering methods
4. **JOIN Operations (36-50)**: Combining data from multiple tables
5. **GROUP BY and Aggregates (51-60)**: Data summarization
6. **Subqueries (61-70)**: Nested query techniques
7. **Advanced Queries (71-80)**: CTEs, UNION, CASE statements
8. **Window Functions (81-90)**: Advanced analytical queries
9. **Complex Real-World Scenarios (91-100)**: Business intelligence and analytics

Each query includes:
- A real-world question/scenario
- Complete SQL solution
- Brief explanation of the result

**Practice Tips:**
- Run queries in sequence to understand progression
- Modify queries to explore variations
- Try combining techniques from different sections
- Focus on understanding the logic, not just memorizing syntax
- Practice writing queries from scratch without looking at solutions

**Database Setup:**
Execute the schema and sample data scripts at the beginning of this document to create your practice environment.

---

**Good luck with your SQL interview preparation!** 🚀
