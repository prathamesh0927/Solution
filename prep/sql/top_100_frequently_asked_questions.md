# Top 100 Most Frequently Asked SQL Interview Questions

## 📋 Table of Contents

1. [Basic SQL Queries (Q1-Q15)](#basic-sql-queries)
2. [Filtering and Searching (Q16-Q25)](#filtering-and-searching)
3. [Joins (Q26-Q40)](#joins)
4. [Aggregation Functions (Q41-Q50)](#aggregation-functions)
5. [Subqueries (Q51-Q60)](#subqueries)
6. [String Functions (Q61-Q65)](#string-functions)
7. [Date and Time Functions (Q66-Q70)](#date-and-time-functions)
8. [Window Functions (Q71-Q80)](#window-functions)
9. [Advanced Queries (Q81-Q90)](#advanced-queries)
10. [Performance and Optimization (Q91-Q100)](#performance-and-optimization)

---

## Basic SQL Queries

### Q1: Find all members from the library
**Query:**
```sql
SELECT * FROM members;
```

### Q2: Get the second highest priced book
**Query:**
```sql
SELECT title, price 
FROM books 
ORDER BY price DESC 
LIMIT 1 OFFSET 1;
```
**Alternative:**
```sql
SELECT MAX(price) AS second_highest
FROM books
WHERE price < (SELECT MAX(price) FROM books);
```

### Q3: Find duplicate emails in members table
**Query:**
```sql
SELECT email, COUNT(*) as count
FROM members
GROUP BY email
HAVING COUNT(*) > 1;
```

### Q4: Delete duplicate records keeping one
**Query:**
```sql
DELETE FROM members
WHERE member_id NOT IN (
    SELECT MIN(member_id)
    FROM members
    GROUP BY email
);
```

### Q5: Find Nth highest salary from staff table
**Query (3rd highest):**
```sql
SELECT DISTINCT salary
FROM staff
ORDER BY salary DESC
LIMIT 1 OFFSET 2;
```
**Using window function:**
```sql
SELECT salary
FROM (
    SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) as rank
    FROM staff
) ranked
WHERE rank = 3;
```

### Q6: Select even numbered rows
**Query:**
```sql
SELECT *
FROM (
    SELECT *, ROW_NUMBER() OVER (ORDER BY member_id) AS row_num
    FROM members
) numbered
WHERE row_num % 2 = 0;
```

### Q7: Select odd numbered rows
**Query:**
```sql
SELECT *
FROM (
    SELECT *, ROW_NUMBER() OVER (ORDER BY member_id) AS row_num
    FROM members
) numbered
WHERE row_num % 2 = 1;
```

### Q8: Find books that are not borrowed
**Query:**
```sql
SELECT title
FROM books
WHERE book_id NOT IN (SELECT DISTINCT book_id FROM borrowing);
```

### Q9: Copy data from one table to another
**Query:**
```sql
INSERT INTO members_backup
SELECT * FROM members;
```

### Q10: Create a view for active members
**Query:**
```sql
CREATE VIEW active_members AS
SELECT member_id, first_name, last_name, email
FROM members
WHERE status = 'ACTIVE';
```

### Q11: Find books with NULL values
**Query:**
```sql
SELECT *
FROM books
WHERE copies_available IS NULL 
   OR price IS NULL;
```

### Q12: Replace NULL values with default
**Query:**
```sql
SELECT 
    title,
    COALESCE(copies_available, 0) AS available,
    COALESCE(price, 0.00) AS price
FROM books;
```

### Q13: Calculate age from birth year
**Query:**
```sql
SELECT 
    author_name,
    birth_year,
    EXTRACT(YEAR FROM CURRENT_DATE) - birth_year AS age
FROM authors;
```

### Q14: Auto-increment handling
**Query:**
```sql
-- For MySQL
ALTER TABLE members AUTO_INCREMENT = 100;

-- For PostgreSQL
ALTER SEQUENCE members_member_id_seq RESTART WITH 100;
```

### Q15: Fetch common records from two tables
**Query:**
```sql
SELECT first_name, last_name, email
FROM members
INTERSECT
SELECT first_name, last_name, email
FROM staff;
```

---

## Filtering and Searching

### Q16: Find names starting with 'J'
**Query:**
```sql
SELECT first_name, last_name
FROM members
WHERE first_name LIKE 'J%';
```

### Q17: Find members whose names end with 'son'
**Query:**
```sql
SELECT first_name, last_name
FROM members
WHERE last_name LIKE '%son';
```

### Q18: Find books published in the last 5 years
**Query:**
```sql
SELECT title, publication_year
FROM books
WHERE publication_year >= EXTRACT(YEAR FROM CURRENT_DATE) - 5;
```

### Q19: Get records between two dates
**Query:**
```sql
SELECT *
FROM borrowing
WHERE borrow_date BETWEEN '2024-01-01' AND '2024-03-31';
```

### Q20: Find books in price range
**Query:**
```sql
SELECT title, price
FROM books
WHERE price BETWEEN 10 AND 20;
```

### Q21: Search for multiple conditions
**Query:**
```sql
SELECT *
FROM members
WHERE membership_type IN ('PREMIUM', 'STUDENT')
  AND status = 'ACTIVE';
```

### Q22: NOT IN operator usage
**Query:**
```sql
SELECT *
FROM books
WHERE category_id NOT IN (1, 2, 3);
```

### Q23: Case-insensitive search
**Query:**
```sql
SELECT *
FROM books
WHERE LOWER(title) LIKE '%harry potter%';
```

### Q24: Find records with specific pattern
**Query:**
```sql
SELECT *
FROM members
WHERE phone LIKE '123%';
```

### Q25: Exclude NULL values
**Query:**
```sql
SELECT *
FROM borrowing
WHERE return_date IS NOT NULL;
```

---

## Joins

### Q26: Inner join two tables
**Query:**
```sql
SELECT m.first_name, m.last_name, b.title
FROM members m
INNER JOIN borrowing br ON m.member_id = br.member_id
INNER JOIN books b ON br.book_id = b.book_id;
```

### Q27: Left join with NULL check
**Query:**
```sql
SELECT m.first_name, m.last_name, COUNT(b.borrow_id) AS total_borrows
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name, m.last_name;
```

### Q28: Right join example
**Query:**
```sql
SELECT b.title, br.rating
FROM book_reviews br
RIGHT JOIN books b ON br.book_id = b.book_id;
```

### Q29: Full outer join
**Query:**
```sql
SELECT m.first_name, b.title
FROM members m
FULL OUTER JOIN borrowing br ON m.member_id = br.member_id
FULL OUTER JOIN books b ON br.book_id = b.book_id;
```

### Q30: Self join to find pairs
**Query:**
```sql
SELECT 
    m1.first_name AS member1,
    m2.first_name AS member2,
    m1.membership_type
FROM members m1
JOIN members m2 ON m1.membership_type = m2.membership_type
    AND m1.member_id < m2.member_id;
```

### Q31: Cross join
**Query:**
```sql
SELECT m.membership_type, c.category_name
FROM (SELECT DISTINCT membership_type FROM members) m
CROSS JOIN categories c;
```

### Q32: Join three tables
**Query:**
```sql
SELECT 
    b.title,
    a.author_name,
    p.publisher_name
FROM books b
JOIN authors a ON b.author_id = a.author_id
JOIN publishers p ON b.publisher_id = p.publisher_id;
```

### Q33: Join with aggregation
**Query:**
```sql
SELECT 
    a.author_name,
    COUNT(b.book_id) AS book_count,
    AVG(b.price) AS avg_price
FROM authors a
LEFT JOIN books b ON a.author_id = b.author_id
GROUP BY a.author_id, a.author_name;
```

### Q34: Join with WHERE clause
**Query:**
```sql
SELECT m.first_name, b.title
FROM members m
JOIN borrowing br ON m.member_id = br.member_id
JOIN books b ON br.book_id = b.book_id
WHERE br.status = 'OVERDUE';
```

### Q35: Join with multiple conditions
**Query:**
```sql
SELECT *
FROM borrowing br1
JOIN borrowing br2 ON br1.member_id = br2.member_id
    AND br1.borrow_id != br2.borrow_id
    AND DATE(br1.borrow_date) = DATE(br2.borrow_date);
```

### Q36: Using USING clause
**Query:**
```sql
SELECT m.first_name, b.title
FROM members m
JOIN borrowing br USING (member_id)
JOIN books b USING (book_id);
```

### Q37: Natural join
**Query:**
```sql
SELECT *
FROM members
NATURAL JOIN borrowing;
```

### Q38: Anti-join (NOT EXISTS)
**Query:**
```sql
SELECT *
FROM members m
WHERE NOT EXISTS (
    SELECT 1 FROM borrowing b WHERE b.member_id = m.member_id
);
```

### Q39: Semi-join (EXISTS)
**Query:**
```sql
SELECT *
FROM books b
WHERE EXISTS (
    SELECT 1 FROM borrowing br WHERE br.book_id = b.book_id
);
```

### Q40: Join with CASE statement
**Query:**
```sql
SELECT 
    m.first_name,
    COUNT(br.borrow_id) AS borrows,
    CASE 
        WHEN COUNT(br.borrow_id) > 3 THEN 'Heavy User'
        WHEN COUNT(br.borrow_id) > 0 THEN 'Regular User'
        ELSE 'New User'
    END AS user_type
FROM members m
LEFT JOIN borrowing br ON m.member_id = br.member_id
GROUP BY m.member_id, m.first_name;
```

---

## Aggregation Functions

### Q41: COUNT with DISTINCT
**Query:**
```sql
SELECT 
    COUNT(*) AS total_borrows,
    COUNT(DISTINCT member_id) AS unique_members,
    COUNT(DISTINCT book_id) AS unique_books
FROM borrowing;
```

### Q42: SUM with GROUP BY
**Query:**
```sql
SELECT 
    member_id,
    SUM(fine_amount) AS total_fines
FROM fines
GROUP BY member_id;
```

### Q43: AVG function
**Query:**
```sql
SELECT 
    category_id,
    ROUND(AVG(price), 2) AS avg_price
FROM books
GROUP BY category_id;
```

### Q44: MAX and MIN
**Query:**
```sql
SELECT 
    MAX(price) AS highest_price,
    MIN(price) AS lowest_price,
    MAX(price) - MIN(price) AS price_range
FROM books;
```

### Q45: GROUP BY with HAVING
**Query:**
```sql
SELECT 
    member_id,
    COUNT(*) AS borrow_count
FROM borrowing
GROUP BY member_id
HAVING COUNT(*) > 2;
```

### Q46: Multiple aggregations
**Query:**
```sql
SELECT 
    category_id,
    COUNT(*) AS book_count,
    AVG(price) AS avg_price,
    SUM(total_copies) AS total_copies,
    MAX(publication_year) AS newest_year
FROM books
GROUP BY category_id;
```

### Q47: GROUP BY multiple columns
**Query:**
```sql
SELECT 
    membership_type,
    status,
    COUNT(*) AS member_count
FROM members
GROUP BY membership_type, status
ORDER BY membership_type, status;
```

### Q48: Conditional aggregation
**Query:**
```sql
SELECT 
    member_id,
    COUNT(*) AS total_borrows,
    COUNT(CASE WHEN status = 'RETURNED' THEN 1 END) AS returned,
    COUNT(CASE WHEN status = 'OVERDUE' THEN 1 END) AS overdue
FROM borrowing
GROUP BY member_id;
```

### Q49: HAVING with multiple conditions
**Query:**
```sql
SELECT 
    author_id,
    COUNT(*) AS book_count,
    AVG(price) AS avg_price
FROM books
GROUP BY author_id
HAVING COUNT(*) > 1 AND AVG(price) > 15;
```

### Q50: Aggregate with ROLLUP
**Query:**
```sql
SELECT 
    membership_type,
    status,
    COUNT(*) AS count
FROM members
GROUP BY ROLLUP(membership_type, status);
```

---

## Subqueries

### Q51: Subquery in WHERE
**Query:**
```sql
SELECT *
FROM books
WHERE price > (SELECT AVG(price) FROM books);
```

### Q52: Subquery with IN
**Query:**
```sql
SELECT *
FROM members
WHERE member_id IN (
    SELECT member_id 
    FROM borrowing 
    WHERE status = 'OVERDUE'
);
```

### Q53: Subquery in SELECT
**Query:**
```sql
SELECT 
    m.first_name,
    m.last_name,
    (SELECT COUNT(*) FROM borrowing WHERE member_id = m.member_id) AS total_borrows
FROM members m;
```

### Q54: Correlated subquery
**Query:**
```sql
SELECT b1.title, b1.price
FROM books b1
WHERE b1.price > (
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.category_id = b1.category_id
);
```

### Q55: Subquery with EXISTS
**Query:**
```sql
SELECT *
FROM books b
WHERE EXISTS (
    SELECT 1 FROM borrowing br 
    WHERE br.book_id = b.book_id 
      AND br.status = 'BORROWED'
);
```

### Q56: Subquery with NOT EXISTS
**Query:**
```sql
SELECT *
FROM members m
WHERE NOT EXISTS (
    SELECT 1 FROM fines f 
    WHERE f.member_id = m.member_id 
      AND f.payment_status = 'UNPAID'
);
```

### Q57: Subquery with ALL
**Query:**
```sql
SELECT *
FROM books
WHERE price >= ALL (
    SELECT price FROM books WHERE category_id = 1
);
```

### Q58: Subquery with ANY
**Query:**
```sql
SELECT *
FROM books
WHERE price > ANY (
    SELECT price FROM books WHERE category_id = 4
);
```

### Q59: Nested subqueries
**Query:**
```sql
SELECT *
FROM members
WHERE member_id IN (
    SELECT member_id FROM borrowing
    WHERE book_id IN (
        SELECT book_id FROM books WHERE price > 20
    )
);
```

### Q60: Subquery in FROM (Derived table)
**Query:**
```sql
SELECT member_type, AVG(borrow_count) AS avg_borrows
FROM (
    SELECT 
        m.membership_type AS member_type,
        COUNT(b.borrow_id) AS borrow_count
    FROM members m
    LEFT JOIN borrowing b ON m.member_id = b.member_id
    GROUP BY m.member_id, m.membership_type
) AS member_stats
GROUP BY member_type;
```

---

## String Functions

### Q61: CONCAT function
**Query:**
```sql
SELECT 
    CONCAT(first_name, ' ', last_name) AS full_name,
    CONCAT(first_name, ' (', membership_type, ')') AS name_with_type
FROM members;
```

### Q62: SUBSTRING function
**Query:**
```sql
SELECT 
    title,
    SUBSTRING(isbn, 1, 3) AS isbn_prefix
FROM books;
```

### Q63: LENGTH and TRIM
**Query:**
```sql
SELECT 
    author_name,
    LENGTH(author_name) AS name_length,
    LENGTH(TRIM(author_name)) AS trimmed_length
FROM authors;
```

### Q64: UPPER and LOWER
**Query:**
```sql
SELECT 
    UPPER(first_name) AS uppercase_name,
    LOWER(email) AS lowercase_email
FROM members;
```

### Q65: REPLACE function
**Query:**
```sql
SELECT 
    title,
    REPLACE(title, 'The', 'A') AS modified_title
FROM books;
```

---

## Date and Time Functions

### Q66: Current date and time
**Query:**
```sql
SELECT 
    CURRENT_DATE AS today,
    CURRENT_TIME AS now,
    CURRENT_TIMESTAMP AS right_now;
```

### Q67: Date arithmetic
**Query:**
```sql
SELECT 
    borrow_date,
    due_date,
    due_date - borrow_date AS loan_period,
    CURRENT_DATE - borrow_date AS days_since_borrow
FROM borrowing;
```

### Q68: EXTRACT function
**Query:**
```sql
SELECT 
    borrow_date,
    EXTRACT(YEAR FROM borrow_date) AS year,
    EXTRACT(MONTH FROM borrow_date) AS month,
    EXTRACT(DAY FROM borrow_date) AS day
FROM borrowing;
```

### Q69: DATE_TRUNC function
**Query:**
```sql
SELECT 
    DATE_TRUNC('month', borrow_date) AS month,
    COUNT(*) AS borrows
FROM borrowing
GROUP BY DATE_TRUNC('month', borrow_date);
```

### Q70: AGE function
**Query:**
```sql
SELECT 
    member_id,
    borrow_date,
    AGE(CURRENT_DATE, borrow_date) AS time_since_borrow
FROM borrowing;
```

---

## Window Functions

### Q71: ROW_NUMBER
**Query:**
```sql
SELECT 
    title,
    price,
    ROW_NUMBER() OVER (ORDER BY price DESC) AS price_rank
FROM books;
```

### Q72: RANK vs DENSE_RANK
**Query:**
```sql
SELECT 
    title,
    price,
    RANK() OVER (ORDER BY price DESC) AS rank,
    DENSE_RANK() OVER (ORDER BY price DESC) AS dense_rank
FROM books;
```

### Q73: PARTITION BY
**Query:**
```sql
SELECT 
    category_id,
    title,
    price,
    ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) AS category_rank
FROM books;
```

### Q74: Running total
**Query:**
```sql
SELECT 
    borrow_date,
    fine_amount,
    SUM(fine_amount) OVER (ORDER BY fine_date) AS running_total
FROM fines;
```

### Q75: LAG and LEAD
**Query:**
```sql
SELECT 
    title,
    price,
    LAG(price) OVER (ORDER BY price) AS previous_price,
    LEAD(price) OVER (ORDER BY price) AS next_price
FROM books;
```

### Q76: FIRST_VALUE and LAST_VALUE
**Query:**
```sql
SELECT 
    member_id,
    borrow_date,
    FIRST_VALUE(borrow_date) OVER (
        PARTITION BY member_id ORDER BY borrow_date
    ) AS first_borrow,
    LAST_VALUE(borrow_date) OVER (
        PARTITION BY member_id ORDER BY borrow_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS last_borrow
FROM borrowing;
```

### Q77: NTILE for quartiles
**Query:**
```sql
SELECT 
    title,
    price,
    NTILE(4) OVER (ORDER BY price) AS price_quartile
FROM books;
```

### Q78: Cumulative distribution
**Query:**
```sql
SELECT 
    title,
    price,
    PERCENT_RANK() OVER (ORDER BY price) AS percentile,
    CUME_DIST() OVER (ORDER BY price) AS cumulative_dist
FROM books;
```

### Q79: Moving average
**Query:**
```sql
SELECT 
    borrow_date,
    COUNT(*) AS daily_borrows,
    AVG(COUNT(*)) OVER (
        ORDER BY borrow_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3day
FROM borrowing
GROUP BY borrow_date;
```

### Q80: Window frame specification
**Query:**
```sql
SELECT 
    member_id,
    borrow_date,
    COUNT(*) OVER (
        PARTITION BY member_id
        ORDER BY borrow_date
        RANGE BETWEEN INTERVAL '30 days' PRECEDING AND CURRENT ROW
    ) AS borrows_last_30_days
FROM borrowing;
```

---

## Advanced Queries

### Q81: Common Table Expression (CTE)
**Query:**
```sql
WITH active_borrowers AS (
    SELECT member_id, COUNT(*) AS borrow_count
    FROM borrowing
    GROUP BY member_id
    HAVING COUNT(*) > 2
)
SELECT m.first_name, m.last_name, ab.borrow_count
FROM members m
JOIN active_borrowers ab ON m.member_id = ab.member_id;
```

### Q82: Recursive CTE
**Query:**
```sql
WITH RECURSIVE numbers AS (
    SELECT 1 AS n
    UNION ALL
    SELECT n + 1
    FROM numbers
    WHERE n < 10
)
SELECT * FROM numbers;
```

### Q83: CASE WHEN
**Query:**
```sql
SELECT 
    title,
    price,
    CASE 
        WHEN price < 12 THEN 'Budget'
        WHEN price BETWEEN 12 AND 20 THEN 'Mid-Range'
        ELSE 'Premium'
    END AS price_category
FROM books;
```

### Q84: PIVOT data
**Query:**
```sql
SELECT 
    membership_type,
    COUNT(CASE WHEN status = 'ACTIVE' THEN 1 END) AS active,
    COUNT(CASE WHEN status = 'INACTIVE' THEN 1 END) AS inactive,
    COUNT(CASE WHEN status = 'SUSPENDED' THEN 1 END) AS suspended
FROM members
GROUP BY membership_type;
```

### Q85: UNPIVOT data
**Query:**
```sql
SELECT member_id, 'BORROWED' AS status, COUNT(*) AS count
FROM borrowing WHERE status = 'BORROWED' GROUP BY member_id
UNION ALL
SELECT member_id, 'RETURNED' AS status, COUNT(*) AS count
FROM borrowing WHERE status = 'RETURNED' GROUP BY member_id;
```

### Q86: Dynamic SQL (Example concept)
**Query:**
```sql
-- PostgreSQL example
DO $$
DECLARE
    table_name TEXT := 'members';
BEGIN
    EXECUTE format('SELECT COUNT(*) FROM %I', table_name);
END $$;
```

### Q87: UNION vs UNION ALL
**Query:**
```sql
-- UNION (removes duplicates)
SELECT email FROM members
UNION
SELECT email FROM staff;

-- UNION ALL (keeps duplicates)
SELECT email FROM members
UNION ALL
SELECT email FROM staff;
```

### Q88: INTERSECT
**Query:**
```sql
SELECT first_name FROM members
INTERSECT
SELECT first_name FROM staff;
```

### Q89: EXCEPT (MINUS)
**Query:**
```sql
SELECT first_name FROM members
EXCEPT
SELECT first_name FROM staff;
```

### Q90: Conditional INSERT
**Query:**
```sql
INSERT INTO members (member_id, first_name, last_name, email, membership_type, status)
SELECT 100, 'Test', 'User', 'test@email.com', 'STANDARD', 'ACTIVE'
WHERE NOT EXISTS (
    SELECT 1 FROM members WHERE email = 'test@email.com'
);
```

---

## Performance and Optimization

### Q91: Create index
**Query:**
```sql
CREATE INDEX idx_members_email ON members(email);
CREATE INDEX idx_borrowing_dates ON borrowing(borrow_date, return_date);
CREATE INDEX idx_books_category ON books(category_id, price);
```

### Q92: Composite index usage
**Query:**
```sql
CREATE INDEX idx_member_status_type ON members(status, membership_type);

-- Query that uses the index
SELECT * FROM members 
WHERE status = 'ACTIVE' AND membership_type = 'PREMIUM';
```

### Q93: EXPLAIN query plan
**Query:**
```sql
EXPLAIN ANALYZE
SELECT m.first_name, COUNT(b.borrow_id)
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id, m.first_name;
```

### Q94: Optimize with EXISTS instead of IN
**Query:**
```sql
-- Slower
SELECT * FROM members
WHERE member_id IN (SELECT member_id FROM borrowing);

-- Faster
SELECT * FROM members m
WHERE EXISTS (SELECT 1 FROM borrowing b WHERE b.member_id = m.member_id);
```

### Q95: Use JOIN instead of subquery
**Query:**
```sql
-- Slower
SELECT 
    m.*,
    (SELECT COUNT(*) FROM borrowing WHERE member_id = m.member_id) AS borrows
FROM members m;

-- Faster
SELECT 
    m.*,
    COUNT(b.borrow_id) AS borrows
FROM members m
LEFT JOIN borrowing b ON m.member_id = b.member_id
GROUP BY m.member_id;
```

### Q96: Avoid SELECT *
**Query:**
```sql
-- Inefficient
SELECT * FROM books WHERE book_id = 1;

-- Efficient
SELECT book_id, title, author_id, price FROM books WHERE book_id = 1;
```

### Q97: Use LIMIT for large datasets
**Query:**
```sql
SELECT title, price
FROM books
ORDER BY price DESC
LIMIT 10;
```

### Q98: Batch operations
**Query:**
```sql
-- Insert multiple rows at once
INSERT INTO members (member_id, first_name, last_name, email, membership_type, status)
VALUES 
    (11, 'User1', 'Last1', 'user1@email.com', 'STANDARD', 'ACTIVE'),
    (12, 'User2', 'Last2', 'user2@email.com', 'PREMIUM', 'ACTIVE'),
    (13, 'User3', 'Last3', 'user3@email.com', 'STUDENT', 'ACTIVE');
```

### Q99: Partition table for performance
**Query:**
```sql
-- PostgreSQL partitioning example
CREATE TABLE borrowing_2024 PARTITION OF borrowing
FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

### Q100: Transaction management
**Query:**
```sql
BEGIN;

UPDATE books 
SET copies_available = copies_available - 1 
WHERE book_id = 1;

INSERT INTO borrowing (borrow_id, member_id, book_id, borrow_date, due_date, status)
VALUES (16, 1, 1, CURRENT_DATE, CURRENT_DATE + INTERVAL '14 days', 'BORROWED');

COMMIT;
-- Or ROLLBACK; if something goes wrong
```

---

## 🎯 Quick Reference Guide

### Most Common Interview Patterns:

1. **Finding duplicates** → GROUP BY + HAVING COUNT(*) > 1
2. **Nth highest value** → ORDER BY + LIMIT/OFFSET or DENSE_RANK()
3. **Running totals** → SUM() OVER (ORDER BY ...)
4. **Gap detection** → LAG/LEAD window functions
5. **Hierarchical data** → Recursive CTEs
6. **Pivoting data** → CASE WHEN + GROUP BY
7. **Top N per group** → ROW_NUMBER() OVER (PARTITION BY ...)
8. **Missing sequences** → Generate series + LEFT JOIN
9. **Date ranges** → BETWEEN + date functions
10. **Performance** → Indexes + EXPLAIN + avoid subqueries

### Key Tips for Interviews:

✅ **DO:**
- Understand the data model first
- Ask clarifying questions
- Write clean, readable SQL
- Consider NULL handling
- Think about edge cases
- Explain your approach
- Optimize for readability first, then performance

❌ **DON'T:**
- Use SELECT * in production
- Forget about NULL values
- Ignore indexes
- Over-complicate simple queries
- Forget to test with sample data
- Ignore data types
- Leave queries uncommented in real code

### Common Mistakes to Avoid:

1. **Using COUNT(column)** when you mean **COUNT(*)**
2. **Forgetting WHERE in UPDATE/DELETE** (will affect all rows!)
3. **Not handling NULLs** in comparisons (NULL != NULL)
4. **Mixing aggregates and non-aggregates** without GROUP BY
5. **Using HAVING instead of WHERE** for non-aggregate filters
6. **Cartesian products** from missing JOIN conditions
7. **Not considering performance** with large datasets
8. **Subqueries in SELECT** causing N+1 query problems

---

## 📚 Additional Practice Resources

- Practice on **LeetCode SQL** section
- Try **HackerRank SQL** challenges  
- Use **SQLZoo** for interactive learning
- Check **Mode Analytics SQL Tutorial**
- Review **PostgreSQL/MySQL documentation**

**Remember:** The best way to master SQL is consistent practice with real datasets!

---

**Good luck with your SQL interviews!** 💪🚀
