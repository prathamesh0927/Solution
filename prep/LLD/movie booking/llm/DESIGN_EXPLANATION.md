# Movie Booking System - Design Explanation

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Design Patterns Used](#design-patterns-used)
3. [Architecture Diagrams](#architecture-diagrams)
4. [Core Components](#core-components)
5. [Thread Safety & Concurrency](#thread-safety--concurrency)
6. [Booking Flow](#booking-flow)
7. [SOLID Principles](#solid-principles)

---

## 🎯 System Overview

This is a **movie ticket booking system** similar to BookMyShow/PVR, designed to handle:
- Multiple theaters across cities
- Concurrent seat bookings
- Different seat types with dynamic pricing
- Temporary seat locking (prevents double booking)
- Payment processing and ticket generation

### Key Requirements Addressed
✅ **Thread-safe seat locking** - Multiple users can't book the same seat  
✅ **Timeout mechanism** - Locked seats auto-release after 5 minutes  
✅ **Flexible pricing** - Different strategies for Regular/Premium/Recliner seats  
✅ **Search functionality** - Find shows by movie, city, and date  
✅ **SOLID principles** - Clean, maintainable, extensible code  

---

## 🎨 Design Patterns Used

### 1. **Singleton Pattern** → `BookingSystem`
**Purpose**: Ensure only one instance of the booking system exists globally.

```
┌─────────────────────────┐
│   BookingSystem         │
├─────────────────────────┤
│ - instance (static)     │
│ - theaters              │
│ - bookings              │
├─────────────────────────┤
│ + getInstance()         │
│ + createBooking()       │
│ + searchShows()         │
└─────────────────────────┘
```

**Why?** Centralized control over all bookings, theaters, and state management.

---

### 2. **Strategy Pattern** → `PricingStrategy`
**Purpose**: Different pricing algorithms for different seat types.

```
                    ┌──────────────────┐
                    │ PricingStrategy  │
                    │   <<interface>>  │
                    ├──────────────────┤
                    │ + calculate()    │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
    ┌─────────▼────────┐ ┌──▼──────────┐ ┌─▼──────────────┐
    │ RegularPricing   │ │PremiumPricing│ │ReclinerPricing │
    ├──────────────────┤ ├──────────────┤ ├────────────────┤
    │ basePrice × 1.0  │ │basePrice×1.5 │ │basePrice × 2.0 │
    └──────────────────┘ └──────────────┘ └────────────────┘
```

**Example**:
- Base price = ₹150
- Regular seat = ₹150
- Premium seat = ₹225
- Recliner seat = ₹300

**Benefits**: Easy to add new pricing strategies (e.g., WeekendPricing, StudentDiscount) without modifying existing code.

---

### 3. **Factory Pattern** → `SeatFactory`
**Purpose**: Centralized seat creation with appropriate pricing strategy.

```java
SeatFactory.create("A1", SeatType.PREMIUM)
    ↓
Creates Seat with PremiumPricing strategy attached
```

**Why?** Encapsulates complex object creation logic. Client code doesn't need to know about pricing strategies.

---

### 4. **Aggregate Root Pattern** → `Show`, `Booking`
**Purpose**: Maintain consistency boundaries and control access to entities.

```
Show (Aggregate Root)
  ├── owns → Screen
  ├── owns → Movie
  └── controls → List<Seat>
  
All seat operations MUST go through Show methods:
  - lockSeats()
  - confirmSeats()
  - releaseSeats()
```

**Why?** Prevents direct seat manipulation, ensuring thread-safe operations.

---

## 🏗️ Architecture Diagrams

### Class Diagram (Core Entities)

```
┌──────────────┐         ┌──────────────┐
│   Theater    │1      * │   Screen     │
│──────────────│◆────────│──────────────│
│ - name       │         │ - id         │
│ - city       │         │ - seats[]    │
│              │         │ - shows[]    │
└──────────────┘         └──────┬───────┘
                                 │
                                 │1
                                 │
                                 │*
                         ┌───────▼───────┐
                         │     Show      │
                         │───────────────│
                         │ - id          │
                         │ - movie       │
                         │ - time        │
                         │ - basePrice   │
                         │ - lock        │
                         └───────────────┘
                                 │
                         ┌───────┴───────┐
                         │               │
                    ┌────▼────┐    ┌─────▼─────┐
                    │  Movie  │    │   Seat    │
                    │─────────│    │───────────│
                    │ - title │    │ - id      │
                    │ - dur   │    │ - type    │
                    └─────────┘    │ - status  │
                                   │ - pricing │
                                   └───────────┘
```

---

### Booking Flow Sequence Diagram

```
User          BookingSystem      Show           Seat         PaymentGateway
 │                 │              │              │                 │
 │──searchShows()─→│              │              │                 │
 │←─[Show list]────│              │              │                 │
 │                 │              │              │                 │
 │─createBooking()→│              │              │                 │
 │                 │──lockSeats()→│              │                 │
 │                 │              │──lock()─────→│                 │
 │                 │              │              │(status=LOCKED)  │
 │                 │              │←─true────────│                 │
 │                 │              │              │                 │
 │                 │              │[Start 5min Timer]              │
 │                 │←─Booking─────│              │                 │
 │←─Booking────────│              │              │                 │
 │                 │              │              │                 │
 │─processPayment()→│─────────────────────────────→processPayment()│
 │                 │←─────────────────────────────────success──────│
 │                 │              │              │                 │
 │─confirmBooking()→│              │              │                 │
 │                 │──confirmSeats()→            │                 │
 │                 │              │──book()─────→│                 │
 │                 │              │              │(status=BOOKED)  │
 │                 │              │              │[Cancel Timer]   │
 │←─Ticket─────────│              │              │                 │
```

---

## 🔧 Core Components

### 1. **Seat Management**

```java
class Seat {
    private SeatStatus status;  // AVAILABLE → LOCKED → BOOKED
    
    synchronized boolean lock() {
        if (status == AVAILABLE) {
            status = LOCKED;
            return true;
        }
        return false;  // Already locked/booked
    }
}
```

**State Transitions**:
```
AVAILABLE ──lock()──→ LOCKED ──book()──→ BOOKED
    ↑                    │
    └────release()───────┘
         (timeout)
```

---

### 2. **Thread-Safe Show Operations**

```java
class Show {
    private final ReentrantReadWriteLock lock;
    
    boolean lockSeats(List<Seat> seats, int timeoutSec) {
        lock.writeLock().lock();  // Exclusive access
        try {
            // Atomic operation: lock all or none
            if (seats.stream().anyMatch(s -> !s.lock())) {
                releaseSeats(seats);
                return false;
            }
            
            // Auto-release after timeout
            new Timer().schedule(new TimerTask() {
                public void run() { releaseSeats(seats); }
            }, timeoutSec * 1000L);
            
            return true;
        } finally {
            lock.writeLock().unlock();
        }
    }
}
```

**Why ReadWriteLock?**
- **Read operations** (getAvailableSeats): Multiple users can read simultaneously
- **Write operations** (lockSeats, confirmSeats): Exclusive access required

---

### 3. **Booking Aggregate**

```java
class Booking {
    private final String id;
    private final User user;
    private final Show show;
    private final List<Seat> seats;
    private final double amount;
    private BookingStatus status;  // PENDING → CONFIRMED/FAILED
    private Ticket ticket;
    
    void confirm() {
        status = CONFIRMED;
        ticket = new Ticket(id, user, show, seats, amount);
    }
}
```

**Encapsulation**: Booking controls its own state transitions and ticket generation.

---

## 🔒 Thread Safety & Concurrency

### Problem: Race Condition
```
Time    User A                  User B
────────────────────────────────────────────
t1      Check seat A1 available
t2                              Check seat A1 available
t3      Lock seat A1
t4                              Lock seat A1 ❌ (CONFLICT!)
```

### Solution: Synchronized Locking

```java
// Seat-level synchronization
synchronized boolean lock() {
    if (status == AVAILABLE) {
        status = LOCKED;
        return true;
    }
    return false;
}

// Show-level synchronization
lock.writeLock().lock();
try {
    // All-or-nothing atomic operation
    if (seats.stream().anyMatch(s -> !s.lock())) {
        releaseSeats(seats);  // Rollback
        return false;
    }
} finally {
    lock.writeLock().unlock();
}
```

### Timeout Mechanism

```
User locks seats → Timer starts (5 min)
                    │
                    ├─→ User completes payment → Timer cancelled → Seats BOOKED
                    │
                    └─→ Timer expires → Seats released → AVAILABLE again
```

**Implementation**:
```java
new Timer(true).schedule(new TimerTask() {
    @Override
    public void run() {
        releaseSeats(seats);  // Auto-release
    }
}, timeoutSec * 1000L);
```

---

## 📊 Booking Flow (Step-by-Step)

### Step 1: Search Shows
```java
List<Show> shows = system.searchShows("Avengers", "Delhi", LocalDate.now());
```

**Logic**:
1. Filter theaters by city
2. Filter screens by movie name
3. Filter shows by date
4. Return matching shows

---

### Step 2: Select Seats
```java
List<Seat> seats = show.getAvailableSeats().subList(0, 2);
```

**Logic**:
1. Acquire read lock
2. Filter seats with status = AVAILABLE
3. Release read lock
4. Return available seats

---

### Step 3: Create Booking
```java
Booking booking = system.createBooking(user, show, seats);
```

**Logic**:
1. Acquire write lock on show
2. Attempt to lock all seats atomically
3. If any seat fails → rollback all
4. Start 5-minute timeout timer
5. Calculate total amount (seat.getPrice() × count)
6. Create booking with status = PENDING
7. Release write lock

---

### Step 4: Process Payment
```java
boolean success = system.processPayment(booking);
```

**Logic**:
1. Call payment gateway (simulated)
2. Return true/false

---

### Step 5: Confirm Booking
```java
system.confirmBooking(booking);
```

**Logic**:
1. Acquire write lock
2. Change seat status: LOCKED → BOOKED
3. Cancel timeout timer
4. Update booking status: PENDING → CONFIRMED
5. Generate ticket
6. Release write lock

---

## ✅ SOLID Principles

### 1. **Single Responsibility Principle (SRP)**
Each class has one reason to change:
- `Seat` → Manages seat state
- `Show` → Manages show scheduling and seat operations
- `Booking` → Manages booking lifecycle
- `BookingSystem` → Orchestrates overall system

---

### 2. **Open/Closed Principle (OCP)**
Open for extension, closed for modification:

```java
// Adding new pricing strategy doesn't modify existing code
class WeekendPricing implements PricingStrategy {
    public double calculate(Seat seat, double basePrice) {
        return basePrice * 1.3;  // 30% weekend surcharge
    }
}
```

---

### 3. **Liskov Substitution Principle (LSP)**
All `PricingStrategy` implementations are interchangeable:

```java
PricingStrategy strategy = new RegularPricing();
strategy = new PremiumPricing();  // Can substitute without breaking
strategy = new ReclinerPricing();  // Can substitute without breaking
```

---

### 4. **Interface Segregation Principle (ISP)**
Small, focused interfaces:

```java
interface PricingStrategy {
    double calculate(Seat seat, double basePrice);  // Single method
}
```

No client is forced to depend on methods it doesn't use.

---

### 5. **Dependency Inversion Principle (DIP)**
Depend on abstractions, not concretions:

```java
class Seat {
    private final PricingStrategy pricing;  // Depends on interface
    
    double getPrice(double basePrice) {
        return pricing.calculate(this, basePrice);  // Not tied to concrete class
    }
}
```

---

## 🎯 Key Design Decisions

### 1. **Why ReentrantReadWriteLock?**
- **Performance**: Multiple users can read available seats simultaneously
- **Safety**: Write operations (booking) get exclusive access
- **Fairness**: Prevents writer starvation

### 2. **Why Timer for Auto-Release?**
- **User Experience**: Don't hold seats forever if user abandons
- **Resource Optimization**: Make seats available for others
- **Real-world behavior**: Mimics actual booking systems (5-10 min timeout)

### 3. **Why Aggregate Root Pattern?**
- **Consistency**: All seat operations go through Show
- **Encapsulation**: Internal seat state hidden from clients
- **Transaction boundary**: Atomic all-or-nothing booking

### 4. **Why Strategy Pattern for Pricing?**
- **Flexibility**: Easy to add dynamic pricing (surge, discounts)
- **Testability**: Can mock pricing strategies
- **Separation of concerns**: Pricing logic separate from seat logic

---

## 🚀 Scalability Considerations

### Current Design (Single Instance)
```
BookingSystem (Singleton)
    └── ConcurrentHashMap<bookingId, Booking>
```

### Production Scale (Distributed)
```
Load Balancer
    ├── App Server 1 ──→ Redis (Distributed Lock)
    ├── App Server 2 ──→ Redis (Distributed Lock)
    └── App Server 3 ──→ Redis (Distributed Lock)
                            ↓
                    Database (PostgreSQL)
```

**Changes needed**:
1. Replace `synchronized` with distributed locks (Redis/Zookeeper)
2. Replace in-memory maps with database
3. Use message queues for timeout handling (RabbitMQ/Kafka)

---

## 📝 Interview Talking Points

### When Explaining to Interviewer:

1. **Start with requirements**: "The system needs to handle concurrent bookings, prevent double-booking, and support flexible pricing."

2. **Highlight patterns**: "I used Strategy for pricing flexibility, Singleton for centralized control, and Factory for clean object creation."

3. **Emphasize thread safety**: "The critical section is seat locking. I used ReentrantReadWriteLock for performance and synchronized methods for atomicity."

4. **Discuss trade-offs**: "Timer-based release is simple but not distributed-system-ready. In production, I'd use Redis with TTL."

5. **Show extensibility**: "Adding new seat types or pricing strategies requires zero changes to existing code—just implement the interface."

6. **Mention SOLID**: "Each class has a single responsibility, and I depend on abstractions (PricingStrategy interface) rather than concrete implementations."

---

## 🧪 Testing Scenarios

### Test Case 1: Concurrent Booking
```java
// Two users try to book same seat simultaneously
Thread t1 = new Thread(() -> system.createBooking(user1, show, seats));
Thread t2 = new Thread(() -> system.createBooking(user2, show, seats));
t1.start(); t2.start();

// Expected: One succeeds, one fails
```

### Test Case 2: Timeout Release
```java
Booking booking = system.createBooking(user, show, seats);
Thread.sleep(6000);  // Wait 6 seconds (timeout = 5 sec)

// Expected: Seats are AVAILABLE again
```

### Test Case 3: Pricing Strategy
```java
Seat regular = SeatFactory.create("A1", SeatType.REGULAR);
Seat premium = SeatFactory.create("A2", SeatType.PREMIUM);

assertEquals(150, regular.getPrice(150));  // 1.0x
assertEquals(225, premium.getPrice(150));  // 1.5x
```

---

## 🎓 Summary

This design demonstrates:
✅ **Clean OOP** with proper encapsulation and abstraction  
✅ **Thread-safe concurrency** using locks and synchronized methods  
✅ **Design patterns** applied pragmatically (not over-engineered)  
✅ **SOLID principles** for maintainable, extensible code  
✅ **Real-world behavior** with timeout mechanisms  
✅ **Interview-ready** explanation with diagrams and trade-offs  

**Total Lines**: ~220 lines of production-quality code suitable for 45-minute LLD interview.
