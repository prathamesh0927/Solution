# Design Ride Sharing (Uber Lite)

**Role:** SDE-2 | **Year:** May 2024 | **Source:** X

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Request ride** with pickup/dropoff locations
- **Match driver** based on proximity
- **Track ride** in real-time
- **Fare calculation** based on distance/time
- **Rating system** for drivers and riders
- **Payment processing**

### Non-Functional Requirements
- Match within 30 seconds
- Support 10K concurrent rides
- Real-time location updates

### Assumptions
- Drivers within 5km radius
- Base fare: $5, per km: $2, per min: $0.5
- Surge pricing during peak hours

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String name;
    String phone;
    UserType type;  // RIDER, DRIVER
    double rating;
}

class Driver extends User {
    String vehicleNumber;
    VehicleType vehicleType;
    DriverStatus status;  // AVAILABLE, BUSY, OFFLINE
    Location currentLocation;
}

class Ride {
    String id;
    String riderId;
    String driverId;
    Location pickup;
    Location dropoff;
    RideStatus status;
    double estimatedFare;
    double actualFare;
    LocalDateTime requestTime;
    LocalDateTime startTime;
    LocalDateTime endTime;
}

enum RideStatus { REQUESTED, ACCEPTED, STARTED, COMPLETED, CANCELLED }

class Location {
    double latitude;
    double longitude;
}

class Payment {
    String rideId;
    double amount;
    PaymentMode mode;
    PaymentStatus status;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface RideService {
    Ride requestRide(String riderId, Location pickup, Location dropoff);
    boolean acceptRide(String driverId, String rideId);
    boolean startRide(String rideId);
    Payment completeRide(String rideId);
    boolean cancelRide(String rideId, String userId);
}

interface MatchingService {
    Driver findNearestDriver(Location pickup, VehicleType type);
}
```

### Flow: Request Ride
1. Rider enters pickup/dropoff
2. Calculate estimated fare
3. **Find nearest available drivers** (within 5km)
4. Send ride request to drivers (top 3)
5. First to accept gets the ride
6. Notify rider with driver details
7. Track driver approaching pickup

### Flow: Matching Algorithm
```java
public Driver findNearestDriver(Location pickup) {
    // Query drivers within radius
    List<Driver> nearbyDrivers = driverRepo.findByLocation(
        pickup.latitude, pickup.longitude, 5.0  // 5km radius
    );
    
    // Filter available
    nearbyDrivers = nearbyDrivers.stream()
        .filter(d -> d.status == DriverStatus.AVAILABLE)
        .collect(Collectors.toList());
    
    // Sort by distance
    nearbyDrivers.sort((d1, d2) -> {
        double dist1 = calculateDistance(pickup, d1.currentLocation);
        double dist2 = calculateDistance(pickup, d2.currentLocation);
        return Double.compare(dist1, dist2);
    });
    
    return nearbyDrivers.isEmpty() ? null : nearbyDrivers.get(0);
}
```

### Flow: Fare Calculation
```java
public double calculateFare(Location pickup, Location dropoff, int durationMinutes) {
    double distance = calculateDistance(pickup, dropoff);  // in km
    
    double baseFare = 5.0;
    double distanceFare = distance * 2.0;
    double timeFare = durationMinutes * 0.5;
    
    double totalFare = baseFare + distanceFare + timeFare;
    
    // Apply surge pricing
    if (isPeakHour()) {
        totalFare *= 1.5;
    }
    
    return totalFare;
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(100),
    phone VARCHAR(15),
    type ENUM('RIDER', 'DRIVER'),
    rating DECIMAL(3,2)
);

CREATE TABLE drivers (
    user_id VARCHAR(36) PRIMARY KEY,
    vehicle_number VARCHAR(20),
    vehicle_type ENUM('SEDAN', 'SUV', 'BIKE'),
    status ENUM('AVAILABLE', 'BUSY', 'OFFLINE'),
    current_lat DECIMAL(10,8),
    current_lng DECIMAL(11,8),
    last_updated TIMESTAMP,
    SPATIAL INDEX idx_location (current_lat, current_lng)
);

CREATE TABLE rides (
    id VARCHAR(36) PRIMARY KEY,
    rider_id VARCHAR(36),
    driver_id VARCHAR(36),
    pickup_lat DECIMAL(10,8),
    pickup_lng DECIMAL(11,8),
    dropoff_lat DECIMAL(10,8),
    dropoff_lng DECIMAL(11,8),
    status ENUM('REQUESTED', 'ACCEPTED', 'STARTED', 'COMPLETED', 'CANCELLED'),
    estimated_fare DECIMAL(10,2),
    actual_fare DECIMAL(10,2),
    request_time TIMESTAMP,
    INDEX idx_rider (rider_id, request_time),
    INDEX idx_driver (driver_id, request_time)
);

-- Find nearby drivers (simplified, use spatial index in production)
SELECT * FROM drivers
WHERE status = 'AVAILABLE'
  AND ABS(current_lat - ?) < 0.05  -- ~5km
  AND ABS(current_lng - ?) < 0.05
ORDER BY (POW(current_lat - ?, 2) + POW(current_lng - ?, 2))
LIMIT 10;

-- Rider's ride history
SELECT * FROM rides
WHERE rider_id = ?
ORDER BY request_time DESC
LIMIT 20;

-- Driver earnings
SELECT SUM(actual_fare) as total_earnings
FROM rides
WHERE driver_id = ? AND status = 'COMPLETED'
  AND request_time > NOW() - INTERVAL 30 DAY;
```

---

## 5. Concurrency Handling

### Problem: Multiple Riders Request Same Driver
**Solution: Optimistic Locking**
```java
class Driver {
    @Version
    int version;
    DriverStatus status;
}

@Transactional
public boolean acceptRide(String driverId, String rideId) {
    Driver driver = driverRepo.findById(driverId);
    if (driver.status != AVAILABLE) {
        return false;
    }
    
    driver.status = BUSY;
    driverRepo.save(driver);  // Fails if version changed
    
    Ride ride = rideRepo.findById(rideId);
    ride.driverId = driverId;
    ride.status = ACCEPTED;
    rideRepo.save(ride);
    
    return true;
}
```

---

## 6. State & Validation Logic

### Ride States
```
NULL → REQUESTED (rider requests)
REQUESTED → ACCEPTED (driver accepts)
ACCEPTED → STARTED (driver picks up)
STARTED → COMPLETED (rider dropped off)
REQUESTED/ACCEPTED → CANCELLED (user cancels)
```

### Edge Cases
- No drivers available: Queue request
- Driver cancels: Find another driver
- Rider cancels after accept: Cancellation fee
- GPS inaccurate: Manual correction
- Payment fails: Retry, block user

---

## 7. Improvements

1. **Route Optimization**: Shortest path algorithm
2. **Carpooling**: Multiple riders, one driver
3. **Scheduled Rides**: Book in advance
4. **Driver Heatmap**: Show demand areas
5. **In-app Chat**: Rider-driver communication
6. **Safety Features**: SOS button, trip sharing

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 7 min
- Matching: 12 min
- Flows: 12 min
- Concurrency: 10 min
- SQL: 8 min
- Improvements: 6 min

### Key Points
- **Geospatial queries** for driver matching
- **Real-time tracking** (WebSocket/polling)
- **Fare calculation** (distance + time + surge)
- **State machine** for ride status
- **Optimistic locking** for driver assignment
