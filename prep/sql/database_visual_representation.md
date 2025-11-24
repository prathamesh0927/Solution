# Library Management System - Database Visual Representation

## Database Schema Diagram

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│    MEMBERS      │         │     BOOKS       │         │    AUTHORS      │
├─────────────────┤         ├─────────────────┤         ├─────────────────┤
│ member_id (PK)  │         │ book_id (PK)    │         │ author_id (PK)  │
│ first_name      │         │ title           │◄────────│ author_name     │
│ last_name       │         │ isbn            │         │ country         │
│ email           │         │ author_id (FK)  │         │ birth_year      │
│ phone           │         │ publisher_id(FK)│         └─────────────────┘
│ address         │         │ category_id (FK)│
│ membership_date │         │ publication_year│         ┌─────────────────┐
│ membership_type │         │ pages           │         │   PUBLISHERS    │
│ status          │         │ copies_available│         ├─────────────────┤
└────────┬────────┘         │ total_copies    │◄────────│ publisher_id(PK)│
         │                  │ price           │         │ publisher_name  │
         │                  └────────┬────────┘         │ country         │
         │                           │                  │ established_year│
         │                           │                  └─────────────────┘
         │                           │
         │                           │                  ┌─────────────────┐
         │                           │                  │   CATEGORIES    │
         │                           │                  ├─────────────────┤
         │                           └──────────────────┤ category_id (PK)│
         │                                              │ category_name   │
         │                                              │ description     │
         │                                              └─────────────────┘
         │
         │          ┌─────────────────┐
         └──────────┤   BORROWING     │
                    ├─────────────────┤
                    │ borrow_id (PK)  │
                    │ member_id (FK)  │
                    │ book_id (FK)    │
                    │ borrow_date     │
                    │ due_date        │
                    │ return_date     │
                    │ fine_amount     │
                    │ status          │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
         │                   │                   │
┌────────▼────────┐  ┌───────▼──────┐  ┌────────▼────────┐
│  RESERVATIONS   │  │    FINES     │  │  BOOK_REVIEWS   │
├─────────────────┤  ├──────────────┤  ├─────────────────┤
│reservation_id(PK│  │fine_id (PK)  │  │ review_id (PK)  │
│ member_id (FK)  │  │member_id (FK)│  │ book_id (FK)    │
│ book_id (FK)    │  │borrow_id (FK)│  │ member_id (FK)  │
│ reservation_date│  │ fine_amount  │  │ rating          │
│ status          │  │ fine_date    │  │ review_text     │
└─────────────────┘  │payment_status│  │ review_date     │
                     │ payment_date │  └─────────────────┘
                     └──────────────┘

                    ┌─────────────────┐
                    │     STAFF       │
                    ├─────────────────┤
                    │ staff_id (PK)   │
                    │ first_name      │
                    │ last_name       │
                    │ position        │
                    │ salary          │
                    │ hire_date       │
                    │ email           │
                    │ department      │
                    └─────────────────┘
```

---

## Table 1: MEMBERS

| member_id | first_name | last_name | email | phone | address | membership_date | membership_type | status |
|-----------|------------|-----------|-------|-------|---------|-----------------|-----------------|--------|
| 1 | John | Doe | john.doe@email.com | 1234567890 | 123 Main St | 2023-01-15 | STANDARD | ACTIVE |
| 2 | Jane | Smith | jane.smith@email.com | 2345678901 | 456 Oak Ave | 2023-02-20 | PREMIUM | ACTIVE |
| 3 | Bob | Johnson | bob.j@email.com | 3456789012 | 789 Pine Rd | 2023-03-10 | STUDENT | ACTIVE |
| 4 | Alice | Williams | alice.w@email.com | 4567890123 | 321 Elm St | 2023-04-05 | STANDARD | INACTIVE |
| 5 | Charlie | Brown | charlie.b@email.com | 5678901234 | 654 Maple Dr | 2023-05-12 | PREMIUM | ACTIVE |
| 6 | Diana | Davis | diana.d@email.com | 6789012345 | 987 Birch Ln | 2023-06-18 | STUDENT | SUSPENDED |
| 7 | Eva | Martinez | eva.m@email.com | 7890123456 | 147 Cedar Way | 2023-07-22 | STANDARD | ACTIVE |
| 8 | Frank | Garcia | frank.g@email.com | 8901234567 | 258 Spruce Ct | 2023-08-30 | PREMIUM | ACTIVE |
| 9 | Grace | Lopez | grace.l@email.com | 9012345678 | 369 Willow Blvd | 2023-09-14 | STUDENT | ACTIVE |
| 10 | Henry | Wilson | henry.w@email.com | 0123456789 | 741 Ash St | 2023-10-08 | STANDARD | ACTIVE |

**Summary:** 10 members total - 7 Active, 1 Inactive, 1 Suspended  
**Membership Types:** 4 Standard, 3 Premium, 3 Student

---

## Table 2: AUTHORS

| author_id | author_name | country | birth_year |
|-----------|-------------|---------|------------|
| 1 | J.K. Rowling | UK | 1965 |
| 2 | George Orwell | UK | 1903 |
| 3 | J.R.R. Tolkien | UK | 1892 |
| 4 | Agatha Christie | UK | 1890 |
| 5 | Stephen King | USA | 1947 |
| 6 | Dan Brown | USA | 1964 |
| 7 | Paulo Coelho | Brazil | 1947 |
| 8 | Haruki Murakami | Japan | 1949 |
| 9 | Gabriel Garcia Marquez | Colombia | 1927 |
| 10 | Margaret Atwood | Canada | 1939 |

**Summary:** 10 renowned authors from 6 different countries

---

## Table 3: PUBLISHERS

| publisher_id | publisher_name | country | established_year |
|--------------|----------------|---------|------------------|
| 1 | Penguin Random House | USA | 1927 |
| 2 | HarperCollins | USA | 1989 |
| 3 | Simon & Schuster | USA | 1924 |
| 4 | Macmillan Publishers | UK | 1843 |
| 5 | Hachette Book Group | USA | 2006 |
| 6 | Scholastic Corporation | USA | 1920 |
| 7 | Oxford University Press | UK | 1586 |
| 8 | Cambridge University Press | UK | 1534 |
| 9 | Wiley | USA | 1807 |
| 10 | Springer Nature | Germany | 2015 |

**Summary:** 10 major publishers, oldest established in 1534

---

## Table 4: CATEGORIES

| category_id | category_name | description |
|-------------|---------------|-------------|
| 1 | Fiction | Fictional literature including novels and short stories |
| 2 | Science Fiction | Speculative fiction based on science and technology |
| 3 | Mystery | Crime and detective fiction |
| 4 | Fantasy | Fantasy and magical realism |
| 5 | Biography | Life stories and memoirs |
| 6 | History | Historical events and analysis |
| 7 | Science | Scientific literature and research |
| 8 | Technology | Technology and computing books |
| 9 | Self-Help | Personal development and motivation |
| 10 | Children | Books for children and young adults |

**Summary:** 10 diverse book categories

---

## Table 5: BOOKS

| book_id | title | isbn | author_id | publisher_id | category_id | publication_year | pages | copies_available | total_copies | price |
|---------|-------|------|-----------|--------------|-------------|------------------|-------|------------------|--------------|-------|
| 1 | Harry Potter and the Philosopher's Stone | 9780747532699 | 1 | 6 | 4 | 1997 | 223 | 3 | 5 | 19.99 |
| 2 | 1984 | 9780451524935 | 2 | 1 | 2 | 1949 | 328 | 2 | 4 | 14.99 |
| 3 | The Lord of the Rings | 9780544003415 | 3 | 2 | 4 | 1954 | 1178 | 1 | 3 | 29.99 |
| 4 | Murder on the Orient Express | 9780062693662 | 4 | 2 | 3 | 1934 | 256 | 4 | 6 | 12.99 |
| 5 | The Shining | 9780307743657 | 5 | 1 | 1 | 1977 | 447 | 2 | 5 | 16.99 |
| 6 | The Da Vinci Code | 9780307474278 | 6 | 1 | 3 | 2003 | 454 | 0 | 4 | 18.99 |
| 7 | The Alchemist | 9780062315007 | 7 | 2 | 1 | 1988 | 208 | 5 | 8 | 13.99 |
| 8 | Norwegian Wood | 9780375704024 | 8 | 1 | 1 | 1987 | 296 | 3 | 4 | 15.99 |
| 9 | One Hundred Years of Solitude | 9780060883287 | 9 | 2 | 1 | 1967 | 417 | 2 | 3 | 17.99 |
| 10 | The Handmaid's Tale | 9780385490818 | 10 | 1 | 2 | 1985 | 311 | 1 | 4 | 15.99 |
| 11 | Harry Potter and the Chamber of Secrets | 9780439064873 | 1 | 6 | 4 | 1998 | 251 | 4 | 5 | 19.99 |
| 12 | Animal Farm | 9780451526342 | 2 | 1 | 1 | 1945 | 112 | 5 | 6 | 9.99 |
| 13 | The Hobbit | 9780547928227 | 3 | 2 | 4 | 1937 | 310 | 3 | 5 | 14.99 |
| 14 | And Then There Were None | 9780062073488 | 4 | 2 | 3 | 1939 | 272 | 2 | 4 | 11.99 |
| 15 | It | 9781501142970 | 5 | 3 | 1 | 1986 | 1138 | 1 | 3 | 22.99 |

**Summary:** 15 books in collection  
**Total Copies:** 66 copies across all books  
**Currently Available:** 38 copies  
**Price Range:** $9.99 - $29.99

---

## Table 6: BORROWING

| borrow_id | member_id | book_id | borrow_date | due_date | return_date | fine_amount | status |
|-----------|-----------|---------|-------------|----------|-------------|-------------|--------|
| 1 | 1 | 1 | 2024-01-10 | 2024-01-24 | 2024-01-20 | 0.00 | RETURNED |
| 2 | 2 | 2 | 2024-01-15 | 2024-01-29 | 2024-02-05 | 30.00 | RETURNED |
| 3 | 3 | 3 | 2024-02-01 | 2024-02-15 | NULL | 0.00 | OVERDUE |
| 4 | 1 | 4 | 2024-02-10 | 2024-02-24 | 2024-02-22 | 0.00 | RETURNED |
| 5 | 4 | 5 | 2024-02-15 | 2024-03-01 | NULL | 0.00 | OVERDUE |
| 6 | 5 | 6 | 2024-03-01 | 2024-03-15 | NULL | 0.00 | BORROWED |
| 7 | 2 | 7 | 2024-03-05 | 2024-03-19 | 2024-03-18 | 0.00 | RETURNED |
| 8 | 6 | 8 | 2024-03-10 | 2024-03-24 | NULL | 0.00 | OVERDUE |
| 9 | 7 | 9 | 2024-03-15 | 2024-03-29 | NULL | 0.00 | BORROWED |
| 10 | 8 | 10 | 2024-03-20 | 2024-04-03 | 2024-04-02 | 0.00 | RETURNED |
| 11 | 3 | 11 | 2024-03-25 | 2024-04-08 | NULL | 0.00 | BORROWED |
| 12 | 9 | 12 | 2024-04-01 | 2024-04-15 | NULL | 0.00 | BORROWED |
| 13 | 10 | 13 | 2024-04-05 | 2024-04-19 | NULL | 0.00 | BORROWED |
| 14 | 1 | 14 | 2024-04-10 | 2024-04-24 | NULL | 0.00 | BORROWED |
| 15 | 2 | 15 | 2024-04-15 | 2024-04-29 | NULL | 0.00 | BORROWED |

**Summary:**  
- **Total Transactions:** 15
- **Returned:** 5 books
- **Currently Borrowed:** 7 books
- **Overdue:** 3 books
- **Late Returns:** 1 (Book ID 2 - returned 7 days late)

---

## Table 7: RESERVATIONS

| reservation_id | member_id | book_id | reservation_date | status |
|----------------|-----------|---------|------------------|--------|
| 1 | 3 | 6 | 2024-03-20 | PENDING |
| 2 | 4 | 3 | 2024-03-22 | PENDING |
| 3 | 5 | 15 | 2024-04-01 | FULFILLED |
| 4 | 7 | 10 | 2024-03-18 | FULFILLED |
| 5 | 9 | 2 | 2024-04-10 | PENDING |
| 6 | 10 | 1 | 2024-04-12 | CANCELLED |

**Summary:**  
- **Total Reservations:** 6
- **Pending:** 3
- **Fulfilled:** 2
- **Cancelled:** 1

---

## Table 8: STAFF

| staff_id | first_name | last_name | position | salary | hire_date | email | department |
|----------|------------|-----------|----------|--------|-----------|-------|------------|
| 1 | Sarah | Thompson | Librarian | 45000.00 | 2020-01-15 | sarah.t@library.com | Operations |
| 2 | Michael | Chen | Assistant Librarian | 35000.00 | 2021-03-20 | michael.c@library.com | Operations |
| 3 | Emily | Rodriguez | Library Manager | 60000.00 | 2019-06-01 | emily.r@library.com | Management |
| 4 | David | Kim | Technical Support | 40000.00 | 2022-02-10 | david.k@library.com | IT |
| 5 | Lisa | Anderson | Acquisitions Specialist | 42000.00 | 2020-09-15 | lisa.a@library.com | Acquisitions |

**Summary:**  
- **Total Staff:** 5 employees
- **Total Payroll:** $222,000/year
- **Departments:** Operations (2), Management (1), IT (1), Acquisitions (1)

---

## Table 9: BOOK_REVIEWS

| review_id | book_id | member_id | rating | review_text | review_date |
|-----------|---------|-----------|--------|-------------|-------------|
| 1 | 1 | 1 | 5 | Absolutely magical! A must-read for all ages. | 2024-01-25 |
| 2 | 2 | 2 | 5 | Dystopian masterpiece. Still relevant today. | 2024-02-10 |
| 3 | 3 | 3 | 4 | Epic fantasy adventure. A bit long but worth it. | 2024-02-20 |
| 4 | 4 | 1 | 4 | Classic mystery. Great plot twists. | 2024-02-28 |
| 5 | 5 | 4 | 3 | Good horror but too scary for me. | 2024-03-10 |
| 6 | 7 | 2 | 5 | Life-changing book. Highly recommended. | 2024-03-22 |
| 7 | 7 | 5 | 5 | Beautiful and inspiring story. | 2024-04-01 |
| 8 | 8 | 6 | 4 | Intriguing plot. Kept me engaged throughout. | 2024-03-28 |
| 9 | 9 | 7 | 5 | Masterpiece of magical realism. | 2024-04-05 |
| 10 | 10 | 8 | 4 | Thought-provoking and chilling. | 2024-04-08 |

**Summary:**  
- **Total Reviews:** 10
- **Average Rating:** 4.4/5
- **5-Star Reviews:** 5
- **4-Star Reviews:** 4
- **3-Star Reviews:** 1
- **Most Reviewed Book:** The Alchemist (2 reviews)

---

## Table 10: FINES

| fine_id | member_id | borrow_id | fine_amount | fine_date | payment_status | payment_date |
|---------|-----------|-----------|-------------|-----------|----------------|--------------|
| 1 | 2 | 2 | 30.00 | 2024-02-06 | PAID | 2024-02-10 |
| 2 | 3 | 3 | 45.00 | 2024-02-20 | UNPAID | NULL |
| 3 | 4 | 5 | 60.00 | 2024-03-10 | UNPAID | NULL |
| 4 | 6 | 8 | 15.00 | 2024-03-30 | WAIVED | 2024-04-01 |

**Summary:**  
- **Total Fines Issued:** $150.00
- **Collected:** $30.00 (20%)
- **Unpaid:** $105.00 (70%)
- **Waived:** $15.00 (10%)

---

## Key Statistics at a Glance

### 📊 Library Metrics

| Metric | Value |
|--------|-------|
| **Total Members** | 10 |
| **Active Members** | 7 (70%) |
| **Total Books** | 15 unique titles |
| **Total Book Copies** | 66 copies |
| **Available Copies** | 38 (58%) |
| **Current Borrowings** | 7 |
| **Overdue Items** | 3 |
| **Average Book Price** | $16.65 |
| **Average Rating** | 4.4/5 |
| **Total Staff** | 5 |

### 📈 Activity Trends

- **Most Active Member:** John Doe, Jane Smith (3 borrows each)
- **Most Borrowed Book:** Each book borrowed once
- **Late Return Rate:** 6.7% (1 out of 15 borrowings)
- **Reservation Rate:** 6 reservations for high-demand books
- **Review Participation:** 60% of books have reviews

### 💰 Financial Summary

- **Total Inventory Value:** ~$1,099
- **Fines Issued:** $150.00
- **Collection Rate:** 20%
- **Annual Staff Cost:** $222,000

---

## Relationship Summary

### One-to-Many Relationships:
- **1 Author** → Many Books (e.g., J.K. Rowling has 2 books)
- **1 Publisher** → Many Books (e.g., HarperCollins publishes 4 books)
- **1 Category** → Many Books (e.g., Fiction has 5 books)
- **1 Member** → Many Borrowings
- **1 Book** → Many Borrowings
- **1 Member** → Many Reviews
- **1 Book** → Many Reviews

### Sample Data Relationships:
- **Member #1 (John Doe)** has borrowed 3 books (#1, #4, #14)
- **Book #7 (The Alchemist)** has 2 reviews (both 5-star)
- **Member #2 (Jane Smith)** paid a $30 fine for late return
- **Member #3 (Bob Johnson)** has $45 in unpaid fines and 1 overdue book
