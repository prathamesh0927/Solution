# Design Elevator System

**Role:** SDE-2 | **Year:** Oct 2024 | **Source:** X

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Request elevator** from floor (up/down button)
- **Select destination** inside elevator
- **Dispatch algorithm** (assign optimal elevator)
- **Door control** (open/close with safety)
- **Display** current floor and direction
- **Emergency stop**

### Non-Functional Requirements
- Minimize wait time
- Maximize throughput
- Handle 100+ requests/hour
- Support 10+ elevators

### Assumptions
- Building: 20 floors
- 4 elevators
- Capacity: 10 people per elevator
- Speed: 1 floor/second

---

## 2. Entities & Data Models

```java
class Building {
    int totalFloors;
    List<Elevator> elevators;
    List<FloorRequest> pendingRequests;
}

class Elevator {
    int id;
    int currentFloor;
    Direction direction;  // UP, DOWN, IDLE
    ElevatorState state;  // MOVING, STOPPED, MAINTENANCE
    int capacity;
    Set<Integer> destinationFloors;  // Buttons pressed inside
    Queue<Integer> upQueue;
    Queue<Integer> downQueue;
}

enum Direction { UP, DOWN, IDLE }
enum ElevatorState { MOVING, STOPPED, DOOR_OPEN, MAINTENANCE }

class FloorRequest {
    int floor;
    Direction direction;  // UP or DOWN
    LocalDateTime timestamp;
}

class ElevatorRequest {
    int elevatorId;
    int destinationFloor;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ElevatorService {
    void requestElevator(int floor, Direction direction);
    void selectDestination(int elevatorId, int floor);
    ElevatorStatus getStatus(int elevatorId);
    void emergencyStop(int elevatorId);
}

interface DispatchService {
    int assignElevator(FloorRequest request);
}
```

### Flow: Request Elevator
1. User presses UP/DOWN button on floor
2. Create FloorRequest
3. **Dispatch algorithm** selects best elevator
4. Add floor to elevator's queue
5. Elevator moves to floor
6. Door opens
7. User enters and selects destination

### Flow: Elevator Movement
```java
public void run() {
    while (true) {
        if (direction == UP) {
            moveUp();
        } else if (direction == DOWN) {
            moveDown();
        } else {
            // IDLE: Wait for requests
            checkPendingRequests();
        }
    }
}

private void moveUp() {
    while (!upQueue.isEmpty()) {
        int nextFloor = upQueue.peek();
        moveTo(nextFloor);
        openDoor();
        upQueue.poll();
        
        // Check if any down requests at this floor
        if (shouldStop(nextFloor)) {
            openDoor();
        }
    }
    direction = DOWN;  // Switch direction
}
```

### Dispatch Algorithms

#### Algorithm 1: Nearest Elevator
```java
public int assignElevator(FloorRequest request) {
    int minDistance = Integer.MAX_VALUE;
    int selectedElevator = -1;
    
    for (Elevator e : elevators) {
        if (e.state == MAINTENANCE) continue;
        
        int distance = Math.abs(e.currentFloor - request.floor);
        
        // Bonus if moving in same direction
        if (e.direction == request.direction) {
            distance /= 2;
        }
        
        if (distance < minDistance) {
            minDistance = distance;
            selectedElevator = e.id;
        }
    }
    return selectedElevator;
}
```

#### Algorithm 2: SCAN (Look Algorithm)
Elevator continues in current direction until no more requests, then reverses.

```java
public void scan() {
    if (direction == UP) {
        // Service all UP requests in ascending order
        Collections.sort(upQueue);
        for (int floor : upQueue) {
            moveTo(floor);
            openDoor();
        }
        upQueue.clear();
        direction = DOWN;
    } else {
        // Service all DOWN requests in descending order
        Collections.sort(downQueue, Collections.reverseOrder());
        for (int floor : downQueue) {
            moveTo(floor);
            openDoor();
        }
        downQueue.clear();
        direction = UP;
    }
}
```

#### Algorithm 3: Zoning
Divide building into zones, assign elevators to zones.

```
Elevator 1: Floors 1-5
Elevator 2: Floors 6-10
Elevator 3: Floors 11-15
Elevator 4: Floors 16-20
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE elevators (
    id INT PRIMARY KEY,
    current_floor INT,
    direction ENUM('UP', 'DOWN', 'IDLE'),
    state ENUM('MOVING', 'STOPPED', 'DOOR_OPEN', 'MAINTENANCE'),
    capacity INT,
    last_updated TIMESTAMP
);

CREATE TABLE floor_requests (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    floor INT,
    direction ENUM('UP', 'DOWN'),
    assigned_elevator_id INT,
    status ENUM('PENDING', 'ASSIGNED', 'COMPLETED'),
    timestamp TIMESTAMP,
    INDEX idx_status (status, timestamp)
);

CREATE TABLE elevator_trips (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    elevator_id INT,
    from_floor INT,
    to_floor INT,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    INDEX idx_elevator (elevator_id, start_time)
);

-- Get available elevators
SELECT * FROM elevators
WHERE state != 'MAINTENANCE'
ORDER BY current_floor;

-- Pending requests
SELECT * FROM floor_requests
WHERE status = 'PENDING'
ORDER BY timestamp;

-- Average wait time
SELECT AVG(TIMESTAMPDIFF(SECOND, timestamp, completed_at)) as avg_wait_seconds
FROM floor_requests
WHERE status = 'COMPLETED' AND timestamp > NOW() - INTERVAL 1 HOUR;

-- Elevator utilization
SELECT elevator_id, COUNT(*) as trips
FROM elevator_trips
WHERE start_time > NOW() - INTERVAL 1 DAY
GROUP BY elevator_id;
```

---

## 5. Concurrency Handling

### Problem: Multiple Requests Simultaneously
**Scenario**: 3 people on floor 5 press UP button

**Solution: Deduplication**
```java
private Set<FloorRequest> pendingRequests = new ConcurrentHashSet<>();

public synchronized void requestElevator(int floor, Direction dir) {
    FloorRequest req = new FloorRequest(floor, dir);
    
    // Check if already pending
    if (pendingRequests.contains(req)) {
        return;  // Ignore duplicate
    }
    
    pendingRequests.add(req);
    assignElevator(req);
}
```

### Problem: Concurrent Destination Selection
**Solution: Thread-safe Queue**
```java
class Elevator {
    private ConcurrentSkipListSet<Integer> upQueue = new ConcurrentSkipListSet<>();
    private ConcurrentSkipListSet<Integer> downQueue = new ConcurrentSkipListSet<>();
    
    public void addDestination(int floor) {
        if (floor > currentFloor) {
            upQueue.add(floor);
        } else {
            downQueue.add(floor);
        }
    }
}
```

### Problem: Elevator State Updates
**Solution: State Machine with Locks**
```java
public synchronized void moveTo(int floor) {
    state = MOVING;
    currentFloor = floor;
    state = STOPPED;
    openDoor();
}
```

---

## 6. State & Validation Logic

### Elevator State Machine
```
IDLE → MOVING (request received)
MOVING → STOPPED (reached floor)
STOPPED → DOOR_OPEN (door opens)
DOOR_OPEN → STOPPED (door closes)
STOPPED → MOVING (next destination)
STOPPED → IDLE (no more requests)
* → MAINTENANCE (emergency/maintenance)
```

### Validations
- Floor number: 1 to totalFloors
- Capacity: Max 10 people
- Door: Only open when stopped
- Emergency: Override all requests

### Edge Cases
- **No available elevators**: Queue request
- **Overweight**: Don't close door, alarm
- **Door obstruction**: Reopen door
- **Power failure**: Emergency mode (nearest floor)
- **Simultaneous requests**: Deduplicate
- **Direction change**: Complete current direction first

---

## 7. Improvements

1. **Predictive Dispatch**: ML to predict peak times
2. **Express Elevators**: Skip floors (e.g., 1 → 10 → 20)
3. **Destination Dispatch**: Enter floor before boarding
4. **Load Balancing**: Distribute load across elevators
5. **Energy Optimization**: Park idle elevators at strategic floors
6. **VIP Mode**: Priority for certain floors/users
7. **Analytics Dashboard**: Wait time, utilization metrics

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Dispatch algorithm: 15 min
- Movement logic: 10 min
- Concurrency: 10 min
- SQL: 7 min
- Edge cases: 5 min

### Key Points
- **SCAN algorithm** (most common)
- **Direction-based queues** (upQueue, downQueue)
- **Dispatch strategy** (nearest, zoning)
- **Thread-safe operations**
- **State machine** for elevator states

### Common Mistakes
- Not handling concurrent requests
- Missing direction logic (elevator doesn't reverse mid-trip)
- Forgetting capacity limits
- Not deduplicating floor requests
- Overcomplicating dispatch algorithm

### Quick Calculations
- 20 floors, 4 elevators
- Average request: 10/hour per floor = 200/hour total
- 200 requests / 4 elevators = 50 requests/elevator/hour
- ~1 request per elevator per minute (manageable)
