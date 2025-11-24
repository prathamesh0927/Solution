# Design Expense Split (Splitwise)

**Role:** SDE-2 | **Year:** Jan 2024 | **Source:** X

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Add expense** with amount and participants
- **Split types**: Equal, Exact, Percentage
- **Settle up**: Record payments between users
- **Balance sheet**: Show who owes whom
- **Groups**: Create expense groups
- **Simplify debts**: Minimize transactions

### Non-Functional Requirements
- Handle 1M+ users
- Real-time balance updates
- Accurate to 2 decimal places

### Assumptions
- Currency: USD (single currency)
- Max 20 participants per expense
- Balances can be negative

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String name;
    String email;
}

class Group {
    String id;
    String name;
    List<String> memberIds;
    LocalDateTime createdAt;
}

class Expense {
    String id;
    String description;
    double amount;
    String paidBy;  // User ID
    String groupId;
    SplitType splitType;
    List<Split> splits;
    LocalDateTime createdAt;
}

enum SplitType { EQUAL, EXACT, PERCENTAGE }

class Split {
    String userId;
    double amount;  // Amount owed by this user
}

class Balance {
    String user1Id;
    String user2Id;
    double amount;  // Positive: user1 owes user2, Negative: user2 owes user1
}

class Settlement {
    String id;
    String fromUserId;
    String toUserId;
    double amount;
    LocalDateTime settledAt;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ExpenseService {
    Expense addExpense(String paidBy, double amount, List<String> participants, SplitType type, Map<String, Double> splits);
    void settleUp(String fromUserId, String toUserId, double amount);
    Map<String, Double> getBalances(String userId);
    List<Balance> simplifyDebts(String groupId);
}
```

### Flow: Add Expense (Equal Split)
1. User A pays $100 for dinner
2. Participants: A, B, C (3 people)
3. Split equally: $100 / 3 = $33.33 each
4. Create expense record
5. **Update balances**:
   - B owes A: $33.33
   - C owes A: $33.33
6. Notify participants

### Flow: Add Expense (Exact Split)
1. User A pays $100
2. Exact splits: B owes $40, C owes $60
3. Update balances accordingly

### Flow: Settle Up
1. B pays A $33.33
2. Create settlement record
3. **Update balance**: B → A = 0
4. Notify both users

### Balance Calculation
```java
public void addExpense(Expense expense) {
    String payer = expense.paidBy;
    
    for (Split split : expense.splits) {
        if (split.userId.equals(payer)) continue;  // Payer doesn't owe themselves
        
        // Update balance between payer and participant
        updateBalance(payer, split.userId, split.amount);
    }
}

private void updateBalance(String creditor, String debtor, double amount) {
    // Ensure consistent ordering (smaller ID first)
    String user1 = creditor.compareTo(debtor) < 0 ? creditor : debtor;
    String user2 = creditor.equals(user1) ? debtor : creditor;
    
    Balance balance = balanceRepo.findByUsers(user1, user2);
    if (balance == null) {
        balance = new Balance(user1, user2, 0);
    }
    
    // Update amount (positive: user1 owes user2, negative: user2 owes user1)
    if (creditor.equals(user1)) {
        balance.amount -= amount;  // user2 owes user1
    } else {
        balance.amount += amount;  // user1 owes user2
    }
    
    balanceRepo.save(balance);
}
```

### Simplify Debts Algorithm
```java
public List<Transaction> simplifyDebts(List<Balance> balances) {
    // Calculate net balance for each user
    Map<String, Double> netBalance = new HashMap<>();
    
    for (Balance b : balances) {
        netBalance.merge(b.user1Id, -b.amount, Double::sum);
        netBalance.merge(b.user2Id, b.amount, Double::sum);
    }
    
    // Separate creditors and debtors
    List<Map.Entry<String, Double>> creditors = new ArrayList<>();
    List<Map.Entry<String, Double>> debtors = new ArrayList<>();
    
    for (Map.Entry<String, Double> entry : netBalance.entrySet()) {
        if (entry.getValue() > 0) {
            creditors.add(entry);
        } else if (entry.getValue() < 0) {
            debtors.add(entry);
        }
    }
    
    // Match creditors with debtors
    List<Transaction> transactions = new ArrayList<>();
    int i = 0, j = 0;
    
    while (i < creditors.size() && j < debtors.size()) {
        double credit = creditors.get(i).getValue();
        double debt = -debtors.get(j).getValue();
        double amount = Math.min(credit, debt);
        
        transactions.add(new Transaction(
            debtors.get(j).getKey(),
            creditors.get(i).getKey(),
            amount
        ));
        
        creditors.get(i).setValue(credit - amount);
        debtors.get(j).setValue(-(debt - amount));
        
        if (creditors.get(i).getValue() == 0) i++;
        if (debtors.get(j).getValue() == 0) j++;
    }
    
    return transactions;
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE expenses (
    id VARCHAR(36) PRIMARY KEY,
    description VARCHAR(255),
    amount DECIMAL(10,2),
    paid_by VARCHAR(36),
    group_id VARCHAR(36),
    split_type ENUM('EQUAL', 'EXACT', 'PERCENTAGE'),
    created_at TIMESTAMP,
    INDEX idx_group (group_id, created_at),
    INDEX idx_payer (paid_by, created_at)
);

CREATE TABLE splits (
    expense_id VARCHAR(36),
    user_id VARCHAR(36),
    amount DECIMAL(10,2),
    PRIMARY KEY (expense_id, user_id)
);

CREATE TABLE balances (
    user1_id VARCHAR(36),
    user2_id VARCHAR(36),
    amount DECIMAL(10,2),
    PRIMARY KEY (user1_id, user2_id),
    CHECK (user1_id < user2_id)  -- Ensure ordering
);

CREATE TABLE settlements (
    id VARCHAR(36) PRIMARY KEY,
    from_user_id VARCHAR(36),
    to_user_id VARCHAR(36),
    amount DECIMAL(10,2),
    settled_at TIMESTAMP
);

-- Get user's balances
SELECT 
    CASE WHEN user1_id = ? THEN user2_id ELSE user1_id END as other_user,
    CASE WHEN user1_id = ? THEN -amount ELSE amount END as balance
FROM balances
WHERE user1_id = ? OR user2_id = ?;

-- Group expenses
SELECT * FROM expenses
WHERE group_id = ?
ORDER BY created_at DESC;

-- User's total expenses
SELECT SUM(amount) as total_paid
FROM expenses
WHERE paid_by = ?;
```

---

## 5. Concurrency Handling

### Problem: Concurrent Expense Additions
**Solution: Row-level Lock**
```sql
SELECT * FROM balances
WHERE user1_id = ? AND user2_id = ?
FOR UPDATE;
```

```java
@Transactional
public void addExpense(Expense expense) {
    // Lock balance rows
    for (Split split : expense.splits) {
        Balance balance = balanceRepo.findWithLock(expense.paidBy, split.userId);
        updateBalance(balance, split.amount);
    }
}
```

---

## 6. State & Validation Logic

### Validations
- Amount > 0
- Splits sum = total amount
- Percentages sum = 100%
- Participants exist

### Edge Cases
- **Payer in participants**: Don't create self-debt
- **Rounding errors**: Use BigDecimal
- **Settle more than owed**: Reject
- **Negative balances**: Allowed (owed vs owing)

---

## 7. Improvements

1. **Multi-currency**: Exchange rates
2. **Recurring Expenses**: Monthly rent
3. **Receipt Scanning**: OCR for bills
4. **Activity Feed**: Timeline of expenses
5. **Reminders**: Notify debtors
6. **Analytics**: Spending patterns

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Split logic: 12 min
- Balance calculation: 12 min
- Simplify debts: 10 min
- SQL: 8 min
- Edge cases: 5 min

### Key Points
- **Balance representation** (user1, user2, amount)
- **Split types** (equal, exact, percentage)
- **Debt simplification** (minimize transactions)
- **Consistent ordering** (user1 < user2)
- **Precision** (use BigDecimal)

### Common Mistakes
- Not handling payer in participants
- Rounding errors (use BigDecimal)
- Inconsistent balance ordering
- Missing debt simplification
- Not validating split sums
