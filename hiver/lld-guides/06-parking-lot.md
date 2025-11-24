# Design Parking Lot System

**Role:** SDE-2 | **Year:** Apr 2025 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Entry**: Vehicle enters, gets ticket with timestamp
- **Exit**: Vehicle exits, pays based on duration
- **Slot Assignment**: Assign nearest available slot
- **Pricing**: Hourly rates vary by vehicle type
- **Multiple Floors**: Support multi-level parking
- **Admin**: Add/remove slots, view occupancy

### Non-Functional Requirements
- Handle 1000+ vehicles
- Real-time slot availability
- Prevent double assignment
- Support multiple entry/exit gates

### Assumptions
- Vehicle types: BIKE, CAR, TRUCK
- Slot types: COMPACT, MEDIUM, LARGE
- Pricing: $10/hr (BIKE), $20/hr (CAR), $50/hr (TRUCK)
- Payment modes: CASH, CARD, UPI

---

## 2. Entities & Data Models

```java
enum VehicleType { BIKE, CAR, TRUCK }
enum SlotType { COMPACT, MEDIUM, LARGE }
enum SlotStatus { AVAILABLE, OCCUPIED, RESERVED, OUT_OF_SERVICE }
enum TicketStatus { ACTIVE, PAID, CANCELLED }

class ParkingLot {
    String id;
    String name;
    List<Floor> floors;
    List<EntryGate> entryGates;
    List<ExitGate> exitGates;
}

class Floor {
    int floorNumber;
    List<Slot> slots;
    Map<SlotType, Integer> availableCount;
}

class Slot {
    String id;
    int floorNumber;
    String slotNumber;    // "F1-A-01"
    SlotType type;
    SlotStatus status;
    Vehicle currentVehicle;
}

class Vehicle {
    String licensePlate;
    VehicleType type;
}

class Ticket {
    String id;
    Vehicle vehicle;
    Slot slot;
    LocalDateTime entryTime;
    LocalDateTime exitTime;
    TicketStatus status;
    EntryGate entryGate;
}

class Payment {
    String id;
    Ticket ticket;
    double amount;
    PaymentMode mode;
    LocalDateTime paymentTime;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ParkingService {
    Ticket vehicleEntry(String licensePlate, VehicleType type, String gateId);
    Payment vehicleExit(String ticketId, PaymentMode mode);
    Slot findAvailableSlot(VehicleType vehicleType, int preferredFloor);
    Map<SlotType, Integer> getAvailability();
}

interface AdminService {
    void addSlot(int floor, SlotType type);
    void markSlotOutOfService(String slotId);
    OccupancyReport getOccupancyReport();
}
```

### Flow: Vehicle Entry
1. Vehicle arrives at entry gate
2. Operator enters license plate + vehicle type
3. **Find available slot**:
   - BIKE → COMPACT slot
   - CAR → MEDIUM or LARGE slot
   - TRUCK → LARGE slot
4. **Assign slot** (mark as OCCUPIED)
5. Generate ticket with entry time
6. Display slot number to driver
7. Return ticket

### Flow: Vehicle Exit
1. Vehicle arrives at exit gate
2. Scan/enter ticket ID
3. **Calculate parking duration**:
   - Duration = exitTime - entryTime
   - Round up to nearest hour
4. **Calculate charges**:
   - Amount = duration * hourly_rate
5. Process payment
6. **Release slot** (mark as AVAILABLE)
7. Mark ticket as PAID
8. Open exit gate

### Flow: Find Available Slot
```java
public Slot findAvailableSlot(VehicleType vehicleType) {
    SlotType requiredType = getRequiredSlotType(vehicleType);
    
    // Strategy 1: Nearest to entry
    for (Floor floor : floors) {
        for (Slot slot : floor.slots) {
            if (slot.type == requiredType && slot.status == AVAILABLE) {
                return slot;
            }
        }
    }
    
    // Strategy 2: Smallest suitable slot
    if (vehicleType == CAR && noMediumSlots) {
        return findSlot(LARGE);  // Upgrade
    }
    
    throw new NoSlotAvailableException();
}
```

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE parking_lots (id, name);
CREATE TABLE floors (id, parking_lot_id, floor_number);
CREATE TABLE slots (
    id VARCHAR(36) PRIMARY KEY,
    floor_id VARCHAR(36),
    slot_number VARCHAR(20),
    slot_type ENUM('COMPACT', 'MEDIUM', 'LARGE'),
    status ENUM('AVAILABLE', 'OCCUPIED', 'RESERVED', 'OUT_OF_SERVICE'),
    INDEX idx_status (status),
    INDEX idx_floor_type (floor_id, slot_type)
);

CREATE TABLE tickets (
    id VARCHAR(36) PRIMARY KEY,
    license_plate VARCHAR(20),
    vehicle_type ENUM('BIKE', 'CAR', 'TRUCK'),
    slot_id VARCHAR(36),
    entry_time TIMESTAMP,
    exit_time TIMESTAMP,
    status ENUM('ACTIVE', 'PAID', 'CANCELLED'),
    entry_gate_id VARCHAR(36),
    INDEX idx_license (license_plate),
    INDEX idx_status (status)
);

CREATE TABLE payments (
    id VARCHAR(36) PRIMARY KEY,
    ticket_id VARCHAR(36),
    amount DECIMAL(10,2),
    payment_mode ENUM('CASH', 'CARD', 'UPI'),
    payment_time TIMESTAMP
);

-- Find available slot
SELECT id, slot_number, floor_id
FROM slots
WHERE status = 'AVAILABLE' AND slot_type = 'MEDIUM'
ORDER BY floor_id, slot_number
LIMIT 1
FOR UPDATE SKIP LOCKED;  -- Prevent concurrent assignment

-- Get availability count
SELECT slot_type, COUNT(*) as available_count
FROM slots
WHERE status = 'AVAILABLE'
GROUP BY slot_type;

-- Get active tickets
SELECT t.id, t.license_plate, s.slot_number, t.entry_time
FROM tickets t
JOIN slots s ON t.slot_id = s.id
WHERE t.status = 'ACTIVE'
ORDER BY t.entry_time;

-- Calculate revenue for today
SELECT SUM(amount) as total_revenue
FROM payments
WHERE DATE(payment_time) = CURDATE();

-- Average parking duration
SELECT AVG(TIMESTAMPDIFF(MINUTE, entry_time, exit_time)) as avg_minutes
FROM tickets
WHERE status = 'PAID' AND exit_time IS NOT NULL;

-- Occupancy rate by floor
SELECT f.floor_number, 
       COUNT(CASE WHEN s.status = 'OCCUPIED' THEN 1 END) as occupied,
       COUNT(*) as total,
       (COUNT(CASE WHEN s.status = 'OCCUPIED' THEN 1 END) * 100.0 / COUNT(*)) as occupancy_rate
FROM floors f
JOIN slots s ON f.id = s.floor_id
GROUP BY f.floor_number;
```

---

## 5. Concurrency Handling

### Critical Problem: Double Slot Assignment
**Scenario**: Two vehicles at different gates assigned same slot

### Solution 1: Database Row Lock (Pessimistic)
```java
@Transactional
public Ticket vehicleEntry(String licensePlate, VehicleType type) {
    // Lock the slot row
    Slot slot = slotRepository.findAvailableSlotWithLock(type);
    
    if (slot == null) {
        throw new NoSlotAvailableException();
    }
    
    // Assign slot
    slot.status = SlotStatus.OCCUPIED;
    slotRepository.save(slot);
    
    // Create ticket
    Ticket ticket = new Ticket(licensePlate, slot, LocalDateTime.now());
    return ticketRepository.save(ticket);
}
```

**SQL:**
```sql
SELECT * FROM slots 
WHERE status = 'AVAILABLE' AND slot_type = ? 
ORDER BY floor_id, slot_number 
LIMIT 1 
FOR UPDATE SKIP LOCKED;
```

**SKIP LOCKED**: If slot locked by another transaction, skip to next available slot.

### Solution 2: Optimistic Locking (Version-based)
```java
class Slot {
    @Version
    int version;
    SlotStatus status;
}

@Transactional
public Ticket vehicleEntry(...) {
    Slot slot = findAvailableSlot();
    
    try {
        slot.status = OCCUPIED;
        slotRepository.save(slot);  // Fails if version changed
    } catch (OptimisticLockException e) {
        // Retry with different slot
        return vehicleEntry(...);
    }
    
    return createTicket(slot);
}
```

### Solution 3: Distributed Lock (Redis)
```java
public Ticket vehicleEntry(...) {
    Slot slot = findAvailableSlot();
    String lockKey = "slot:lock:" + slot.id;
    
    boolean locked = redisLock.tryLock(lockKey, 5, TimeUnit.SECONDS);
    if (!locked) {
        throw new SlotLockException();
    }
    
    try {
        // Double-check availability
        if (slot.status != AVAILABLE) {
            throw new SlotUnavailableException();
        }
        
        slot.status = OCCUPIED;
        slotRepository.save(slot);
        return createTicket(slot);
    } finally {
        redisLock.unlock(lockKey);
    }
}
```

### Recommended: Pessimistic Lock with SKIP LOCKED
- Guarantees consistency
- No retry logic needed
- Works across multiple servers
- PostgreSQL, MySQL 8.0+ support

---

## 6. State & Validation Logic

### Slot State Machine
```
AVAILABLE → OCCUPIED (vehicle entry)
OCCUPIED → AVAILABLE (vehicle exit)
AVAILABLE → OUT_OF_SERVICE (maintenance)
OUT_OF_SERVICE → AVAILABLE (maintenance done)
```

### Ticket State Machine
```
NULL → ACTIVE (vehicle entry)
ACTIVE → PAID (payment success)
ACTIVE → CANCELLED (admin cancels)
```

### Validations
1. **Vehicle Entry**
   - License plate format valid
   - Vehicle type specified
   - Available slot exists
   - Vehicle not already parked (check active tickets)

2. **Vehicle Exit**
   - Ticket exists and ACTIVE
   - Ticket not expired (optional)
   - Payment amount correct

3. **Slot Assignment**
   - Slot type matches vehicle type
   - Slot is AVAILABLE
   - Slot not OUT_OF_SERVICE

### Edge Cases
- **Vehicle enters twice**: Check for active ticket, reject or cancel old ticket
- **Lost ticket**: Charge maximum fee (e.g., 24 hours)
- **Payment failure**: Keep slot occupied, retry payment
- **Exit without payment**: Block exit gate, require payment
- **Slot full**: Show "Parking Full" at entry
- **Grace period**: First 15 minutes free
- **Maximum duration**: Charge max 24 hours

---

## 7. Improvements

### After Core Flow

1. **Reservation System**
   - Pre-book slots online
   - Reserve for 30 minutes
   - Premium pricing

2. **Dynamic Pricing**
   - Peak hours: 1.5x rate
   - Off-peak: 0.8x rate
   - Weekend surcharge

3. **Slot Optimization**
   - Guide vehicles to optimal floor
   - Balance load across floors
   - Minimize search time

4. **Valet Parking**
   - Staff parks vehicle
   - Retrieve on exit
   - Premium service

5. **EV Charging Slots**
   - Dedicated slots with chargers
   - Charge for electricity
   - Longer parking allowed

6. **Mobile App**
   - Find parking availability
   - Navigate to slot
   - Pay via app
   - Digital ticket

7. **Analytics Dashboard**
   - Real-time occupancy
   - Revenue trends
   - Peak hours analysis
   - Slot utilization

8. **Automated Gates**
   - License plate recognition (LPR)
   - RFID tags
   - No manual ticket

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- APIs + Flows: 12 min
- Concurrency: 15 min
- SQL: 10 min
- Edge cases: 10 min

### Key Points to Emphasize
- **Slot assignment strategy** (nearest, smallest suitable)
- **Pessimistic locking** with SKIP LOCKED
- **State transitions** (AVAILABLE → OCCUPIED → AVAILABLE)
- **Pricing calculation** (round up to hour)
- **Prevent double assignment**

### Common Mistakes
- Not handling concurrent slot assignment
- Missing vehicle type to slot type mapping
- Forgetting to release slot on exit
- Not validating ticket status before payment
- Overcomplicating slot selection algorithm

### Quick Calculations
- 1000 slots, 80% occupancy = 800 vehicles
- Average stay: 2 hours
- Turnover: 800 / 2 = 400 vehicles/hour
- 4 entry gates: 100 vehicles/hour/gate
- 1.7 vehicles/minute/gate (manageable)
