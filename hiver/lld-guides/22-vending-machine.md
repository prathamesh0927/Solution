# Design Vending Machine

**Role:** SDE-2 | **Year:** Dec 2023 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Select product** by code (A1, B2, etc.)
- **Insert coins/notes** (payment)
- **Dispense product** if sufficient payment
- **Return change** in coins
- **Refund** if cancelled
- **Inventory management**

### Non-Functional Requirements
- Handle concurrent users (one at a time)
- Accurate coin/note counting
- Fault-tolerant

### Assumptions
- Coins: 1, 5, 10, 25 cents
- Notes: $1, $5, $10
- Products: $0.50 to $5.00
- Inventory: 10 slots, 10 items each

---

## 2. Entities & Data Models

```java
class VendingMachine {
    Inventory inventory;
    CoinInventory coinInventory;
    MachineState state;
    double currentAmount;
    Product selectedProduct;
}

enum MachineState {
    IDLE, ACCEPTING_PAYMENT, DISPENSING, RETURNING_CHANGE
}

class Product {
    String code;  // "A1"
    String name;
    double price;
    int quantity;
}

class Inventory {
    Map<String, Product> products;
}

class CoinInventory {
    Map<Coin, Integer> coins;
}

enum Coin {
    PENNY(0.01), NICKEL(0.05), DIME(0.10), QUARTER(0.25);
    double value;
}

enum Note {
    ONE(1.0), FIVE(5.0), TEN(10.0);
    double value;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface VendingMachineService {
    void selectProduct(String code);
    void insertCoin(Coin coin);
    void insertNote(Note note);
    Product dispenseProduct();
    Map<Coin, Integer> returnChange();
    void cancel();
}
```

### Flow: Purchase Product
1. User selects product (A1)
2. Machine displays price ($1.50)
3. State: IDLE → ACCEPTING_PAYMENT
4. User inserts coins/notes
5. Machine tracks currentAmount
6. When currentAmount >= price:
   - State: ACCEPTING_PAYMENT → DISPENSING
   - Dispense product
   - Calculate change
   - State: DISPENSING → RETURNING_CHANGE
   - Return change in coins
   - State: RETURNING_CHANGE → IDLE

### State Machine Implementation
```java
class VendingMachine {
    private MachineState state = MachineState.IDLE;
    private Product selectedProduct;
    private double currentAmount = 0;
    
    public void selectProduct(String code) {
        if (state != MachineState.IDLE) {
            throw new IllegalStateException("Machine busy");
        }
        
        Product product = inventory.getProduct(code);
        if (product == null || product.quantity == 0) {
            throw new ProductUnavailableException();
        }
        
        selectedProduct = product;
        state = MachineState.ACCEPTING_PAYMENT;
        System.out.println("Price: $" + product.price);
    }
    
    public void insertCoin(Coin coin) {
        if (state != MachineState.ACCEPTING_PAYMENT) {
            throw new IllegalStateException("Select product first");
        }
        
        currentAmount += coin.value;
        coinInventory.addCoin(coin);
        System.out.println("Inserted: $" + coin.value + ", Total: $" + currentAmount);
        
        if (currentAmount >= selectedProduct.price) {
            dispenseProduct();
        }
    }
    
    private void dispenseProduct() {
        state = MachineState.DISPENSING;
        
        // Dispense product
        inventory.decrementQuantity(selectedProduct.code);
        System.out.println("Dispensing: " + selectedProduct.name);
        
        // Calculate and return change
        double change = currentAmount - selectedProduct.price;
        if (change > 0) {
            returnChange(change);
        }
        
        // Reset
        reset();
    }
    
    private void returnChange(double change) {
        state = MachineState.RETURNING_CHANGE;
        
        Map<Coin, Integer> changeCoins = calculateChange(change);
        for (Map.Entry<Coin, Integer> entry : changeCoins.entrySet()) {
            coinInventory.removeCoin(entry.getKey(), entry.getValue());
            System.out.println("Returning: " + entry.getValue() + " x " + entry.getKey());
        }
    }
    
    private Map<Coin, Integer> calculateChange(double change) {
        Map<Coin, Integer> result = new HashMap<>();
        int changeInCents = (int) Math.round(change * 100);
        
        // Greedy algorithm (largest to smallest)
        Coin[] coins = {Coin.QUARTER, Coin.DIME, Coin.NICKEL, Coin.PENNY};
        
        for (Coin coin : coins) {
            int coinValue = (int) (coin.value * 100);
            int count = changeInCents / coinValue;
            
            // Check availability
            int available = coinInventory.getCount(coin);
            count = Math.min(count, available);
            
            if (count > 0) {
                result.put(coin, count);
                changeInCents -= count * coinValue;
            }
        }
        
        if (changeInCents > 0) {
            throw new InsufficientChangeException();
        }
        
        return result;
    }
    
    public void cancel() {
        if (state != MachineState.ACCEPTING_PAYMENT) {
            return;
        }
        
        // Refund inserted amount
        returnChange(currentAmount);
        reset();
    }
    
    private void reset() {
        state = MachineState.IDLE;
        selectedProduct = null;
        currentAmount = 0;
    }
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE products (
    code VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(5,2),
    quantity INT
);

CREATE TABLE coin_inventory (
    coin_type VARCHAR(20) PRIMARY KEY,
    quantity INT
);

CREATE TABLE transactions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    product_code VARCHAR(10),
    amount_paid DECIMAL(5,2),
    change_returned DECIMAL(5,2),
    timestamp TIMESTAMP
);

-- Get product
SELECT * FROM products WHERE code = ?;

-- Update inventory
UPDATE products SET quantity = quantity - 1 WHERE code = ?;

-- Get coin count
SELECT quantity FROM coin_inventory WHERE coin_type = ?;

-- Sales report
SELECT product_code, COUNT(*) as sales, SUM(amount_paid) as revenue
FROM transactions
WHERE timestamp > NOW() - INTERVAL 1 DAY
GROUP BY product_code;
```

---

## 5. Concurrency Handling

### Problem: Multiple Users
**Solution: Single User Lock**
```java
private final ReentrantLock machineLock = new ReentrantLock();

public void selectProduct(String code) {
    if (!machineLock.tryLock()) {
        throw new MachineInUseException();
    }
    
    try {
        // Process selection
    } finally {
        // Lock released in reset()
    }
}

private void reset() {
    state = MachineState.IDLE;
    machineLock.unlock();
}
```

---

## 6. State & Validation Logic

### State Transitions
```
IDLE → ACCEPTING_PAYMENT (product selected)
ACCEPTING_PAYMENT → DISPENSING (payment sufficient)
DISPENSING → RETURNING_CHANGE (product dispensed)
RETURNING_CHANGE → IDLE (change returned)
ACCEPTING_PAYMENT → IDLE (cancel)
```

### Validations
- Product exists and in stock
- Payment >= price
- Sufficient change available
- Valid coin/note

### Edge Cases
- **Insufficient change**: Reject large notes
- **Product out of stock**: Show error
- **Exact payment**: No change needed
- **Cancel**: Refund all inserted money
- **Coin jam**: Maintenance mode

---

## 7. Improvements

1. **Card Payment**: Credit/debit cards
2. **Digital Display**: Touch screen
3. **Remote Monitoring**: IoT for inventory
4. **Dynamic Pricing**: Time-based pricing
5. **Promotions**: Buy 2 get 1 free
6. **Temperature Control**: For beverages

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- State machine: 15 min
- Payment logic: 10 min
- Change calculation: 10 min
- Concurrency: 8 min
- Edge cases: 7 min
- Improvements: 5 min

### Key Points
- **State machine** (IDLE → ACCEPTING_PAYMENT → DISPENSING → RETURNING_CHANGE)
- **Change calculation** (greedy algorithm)
- **Coin inventory** management
- **Single user** at a time
- **Validation** at each step

### Common Mistakes
- Not handling insufficient change
- Missing state machine
- Allowing concurrent users
- Not tracking coin inventory
- Forgetting cancel/refund
