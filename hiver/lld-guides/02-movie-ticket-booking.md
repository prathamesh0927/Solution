# Design Movie Ticket Booking System

**Role:** SDE-2 | **Year:** Aug 2025 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Search movies** by city, theater, date
- **View showtimes** and seat availability
- **Book tickets** (select seats, payment)
- **Cancel booking** with refund
- **Admin**: Add movies, theaters, shows

### Non-Functional Requirements
- Handle concurrent bookings (no double-booking)
- Real-time seat availability
- Support 1000+ concurrent users

### Assumptions
- Single city initially
- Payment gateway integration (mock)
- Seat types: REGULAR, PREMIUM, VIP
- Booking holds seat for 10 minutes

---

## 2. Entities & Data Models

```java
class Movie {
    String id;
    String title;
    String language;
    int durationMinutes;
    String genre;
}

class Theater {
    String id;
    String name;
    String city;
    List<Screen> screens;
}

class Screen {
    String id;
    String screenNumber;
    int totalSeats;
    List<Seat> seats;
}

class Seat {
    String id;
    String seatNumber;  // "A1", "B5"
    SeatType type;      // REGULAR, PREMIUM, VIP
    SeatStatus status;  // AVAILABLE, BOOKED, BLOCKED
}

class Show {
    String id;
    Movie movie;
    Screen screen;
    LocalDateTime startTime;
    Map<SeatType, Double> pricing;
}

class Booking {
    String id;
    User user;
    Show show;
    List<Seat> seats;
    BookingStatus status;  // PENDING, CONFIRMED, CANCELLED
    double totalAmount;
    LocalDateTime bookingTime;
    LocalDateTime expiryTime;  // 10 min hold
}

class Payment {
    String id;
    Booking booking;
    double amount;
    PaymentStatus status;  // SUCCESS, FAILED, PENDING
    PaymentMode mode;      // CARD, UPI, WALLET
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface BookingService {
    List<Movie> searchMovies(String city, String date);
    List<Show> getShows(String movieId, String theaterId, String date);
    List<Seat> getAvailableSeats(String showId);
    Booking createBooking(String userId, String showId, List<String> seatIds);
    Payment processPayment(String bookingId, PaymentDetails details);
    boolean cancelBooking(String bookingId);
}
```

### Flow: Search & Browse
1. User searches movies by city
2. Select movie → Get theaters showing it
3. Select theater → Get available showtimes
4. Select show → Get seat layout with availability

### Flow: Book Tickets
1. User selects seats (1-10 seats)
2. **Validate**: Seats available + not blocked
3. **Block seats** (status = BLOCKED, 10 min timer)
4. Create booking (status = PENDING)
5. User proceeds to payment
6. **Payment success** → Booking CONFIRMED, Seats BOOKED
7. **Payment failed/timeout** → Release seats, Cancel booking

### Flow: Cancel Booking
1. Validate booking exists + user owns it
2. Check cancellation policy (e.g., 2 hours before show)
3. Mark booking as CANCELLED
4. Release seats (status = AVAILABLE)
5. Initiate refund

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE movies (id, title, language, duration, genre);
CREATE TABLE theaters (id, name, city);
CREATE TABLE screens (id, theater_id, screen_number, total_seats);
CREATE TABLE seats (id, screen_id, seat_number, seat_type);
CREATE TABLE shows (id, movie_id, screen_id, start_time);
CREATE TABLE bookings (id, user_id, show_id, status, total_amount, booking_time);
CREATE TABLE booking_seats (booking_id, seat_id);

-- Get available seats for a show
SELECT s.id, s.seat_number, s.seat_type
FROM seats s
WHERE s.screen_id = (SELECT screen_id FROM shows WHERE id = ?)
  AND s.id NOT IN (
    SELECT seat_id FROM booking_seats bs
    JOIN bookings b ON bs.booking_id = b.id
    WHERE b.show_id = ? AND b.status IN ('CONFIRMED', 'PENDING')
  );

-- Get shows for a movie in a city on a date
SELECT sh.id, sh.start_time, t.name, sc.screen_number
FROM shows sh
JOIN screens sc ON sh.screen_id = sc.id
JOIN theaters t ON sc.theater_id = t.id
WHERE sh.movie_id = ? 
  AND t.city = ?
  AND DATE(sh.start_time) = ?
ORDER BY sh.start_time;

-- Count available seats by type
SELECT s.seat_type, COUNT(*) as available_count
FROM seats s
WHERE s.screen_id = ?
  AND s.id NOT IN (
    SELECT seat_id FROM booking_seats bs
    JOIN bookings b ON bs.booking_id = b.id
    WHERE b.show_id = ? AND b.status IN ('CONFIRMED', 'PENDING')
  )
GROUP BY s.seat_type;
```

---

## 5. Concurrency Handling

### Critical Problem: Double Booking
**Scenario**: Users A and B select same seat simultaneously

### Solution 1: Pessimistic Locking (Row-level)
```java
@Transactional
public Booking createBooking(String userId, String showId, List<String> seatIds) {
    // Lock seat rows
    List<Seat> seats = seatRepository.findByIdInWithLock(seatIds);
    
    // Check all seats available
    for (Seat seat : seats) {
        if (seat.status != SeatStatus.AVAILABLE) {
            throw new SeatUnavailableException();
        }
    }
    
    // Block seats
    seats.forEach(s -> s.status = SeatStatus.BLOCKED);
    seatRepository.saveAll(seats);
    
    // Create booking
    Booking booking = new Booking(...);
    return bookingRepository.save(booking);
}
```

**SQL:**
```sql
SELECT * FROM seats WHERE id IN (?, ?, ?) FOR UPDATE;
```

**Pros:** Guaranteed consistency  
**Cons:** Locks held during transaction, lower throughput

### Solution 2: Optimistic Locking (Version-based)
```java
class Seat {
    @Version
    int version;
    // ... other fields
}

public Booking createBooking(...) {
    try {
        // Attempt to update seats
        seats.forEach(s -> s.status = BLOCKED);
        seatRepository.saveAll(seats);  // Throws if version mismatch
    } catch (OptimisticLockException e) {
        throw new SeatUnavailableException("Seat already booked");
    }
}
```

**Pros:** Better throughput, no locks  
**Cons:** Retry logic needed, can fail under high contention

### Solution 3: Distributed Lock (Redis)
```java
public Booking createBooking(...) {
    String lockKey = "show:" + showId + ":seats:" + seatIds;
    boolean acquired = redisLock.tryLock(lockKey, 5, TimeUnit.SECONDS);
    
    if (!acquired) {
        throw new ConcurrentBookingException();
    }
    
    try {
        // Check and block seats
        // Create booking
    } finally {
        redisLock.unlock(lockKey);
    }
}
```

**Pros:** Works across multiple servers  
**Cons:** External dependency, complexity

### Recommended: Pessimistic locking with timeout
- Use `SELECT FOR UPDATE SKIP LOCKED` (PostgreSQL)
- If seat locked, immediately show as unavailable
- 10-second lock timeout

---

## 6. State & Validation Logic

### Booking State Machine
```
NULL → PENDING (seats blocked, awaiting payment)
PENDING → CONFIRMED (payment success)
PENDING → CANCELLED (payment failed/timeout)
CONFIRMED → CANCELLED (user cancels)
```

### Validations
1. **Seat Selection**
   - Min 1, Max 10 seats
   - All seats in same show
   - All seats available

2. **Payment**
   - Booking must be PENDING
   - Amount matches seat pricing
   - Within 10-minute window

3. **Cancellation**
   - Booking must be CONFIRMED
   - Show start time > 2 hours away
   - User owns the booking

### Edge Cases
- **Timeout handling**: Background job releases PENDING bookings after 10 min
- **Show start time passed**: Can't book past shows
- **Partial seat availability**: If 3/5 seats unavailable, fail entire booking
- **Concurrent cancellation**: Use optimistic locking on booking
- **Refund failures**: Retry mechanism, manual intervention

---

## 7. Improvements

### After Core Flow
1. **Seat Hold Queue**
   - Priority queue for released seats
   - Notify waiting users

2. **Dynamic Pricing**
   - Surge pricing for high demand
   - Early bird discounts

3. **Recommendation Engine**
   - Suggest movies based on history
   - Popular shows in user's area

4. **Caching Strategy**
   - Cache movie list (1 hour TTL)
   - Cache seat availability (30 sec TTL)
   - Invalidate on booking

5. **Waitlist Feature**
   - Users join waitlist for sold-out shows
   - Auto-notify on cancellations

6. **Analytics**
   - Occupancy rate per show
   - Revenue per screen
   - Peak booking times

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 10 min
- APIs + Flows: 15 min
- Concurrency: 15 min
- SQL: 8 min
- Edge cases: 7 min

### Key Points to Emphasize
- Seat blocking with timeout (prevents inventory loss)
- Pessimistic locking for seat booking
- State transitions (PENDING → CONFIRMED)
- Background job for timeout cleanup

### Common Mistakes
- Not handling seat blocking timeout
- Missing concurrent booking prevention
- Forgetting to validate show timing
- Not considering partial booking failures
