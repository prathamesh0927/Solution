// MovieBookingSystem.java
// Hiver LLD Interview: Movie Ticket Booking (220 lines)
// Focus: OOP, SOLID, Strategy, Singleton, Thread-safe seat locking

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantReadWriteLock;

/* ==================== DESIGN PATTERNS USED ====================
 * 1. Singleton        → BookingSystem
 * 2. Strategy         → PricingStrategy
 * 3. Factory          → SeatFactory
 * 4. Aggregate Root   → Show, Booking
 * 5. Value Object     → Seat
 * 6. Thread-safe Lock → ReentrantReadWriteLock + Timer
 */

public class MovieBookingSystem {
    public static void main(String[] args) {
        BookingSystem system = BookingSystem.getInstance();

        // Setup
        Theater pvr = new Theater("PVR", "Delhi");
        Movie movie = new Movie("M001", "Avengers", 180);
        Show show = pvr.addShow(movie, LocalDateTime.now().plusHours(3), 150);

        system.addTheater(pvr);

        User user = new User("U1", "Rahul");

        // Search & Book
        system.searchShows("Avengers", "Delhi", LocalDateTime.now().toLocalDate())
                .forEach(System.out::println);

        List<Seat> seats = show.getAvailableSeats().subList(0, 2);
        Booking booking = system.createBooking(user, show, seats);
        if (booking != null && system.processPayment(booking)) {
            system.confirmBooking(booking);
            System.out.println("Success: " + booking.getTicket());
        }
    }
}

/* ==================== STRATEGY PATTERN: Pricing ==================== */
interface PricingStrategy {
    double calculate(Seat seat, double basePrice);
}

class RegularPricing implements PricingStrategy {
    public double calculate(Seat seat, double basePrice) {
        return basePrice;
    }
}

class PremiumPricing implements PricingStrategy {
    public double calculate(Seat seat, double basePrice) {
        return basePrice * 1.5;
    }
}

class ReclinerPricing implements PricingStrategy {
    public double calculate(Seat seat, double basePrice) {
        return basePrice * 2.0;
    }
}

/* ==================== FACTORY PATTERN: Seat Creation ==================== */
class SeatFactory {
    static Seat create(String id, SeatType type) {
        return new Seat(id, type, pricingStrategyFor(type));
    }

    private static PricingStrategy pricingStrategyFor(SeatType type) {
        return switch (type) {
            case REGULAR -> new RegularPricing();
            case PREMIUM -> new PremiumPricing();
            case RECLINER -> new ReclinerPricing();
        };
    }
}

/* ==================== DOMAIN MODEL ==================== */
enum SeatType {
    REGULAR, PREMIUM, RECLINER
}

enum SeatStatus {
    AVAILABLE, LOCKED, BOOKED
}

enum BookingStatus {
    PENDING, CONFIRMED, FAILED
}

class Seat {
    private final String id;
    private final SeatType type;
    private final PricingStrategy pricing;
    private SeatStatus status = SeatStatus.AVAILABLE;

    Seat(String id, SeatType type, PricingStrategy pricing) {
        this.id = id;
        this.type = type;
        this.pricing = pricing;
    }

    synchronized boolean lock() {
        if (status == SeatStatus.AVAILABLE) {
            status = SeatStatus.LOCKED;
            return true;
        }
        return false;
    }

    synchronized void book() {
        status = SeatStatus.BOOKED;
    }

    synchronized void release() {
        status = SeatStatus.AVAILABLE;
    }

    double getPrice(double basePrice) {
        return pricing.calculate(this, basePrice);
    }

    SeatStatus getStatus() {
        return status;
    }

    @Override
    public String toString() {
        return id + "(" + type + ")";
    }
}

class Movie {
    private final String id, title;
    private final int duration;

    Movie(String id, String title, int duration) {
        this.id = id;
        this.title = title;
        this.duration = duration;
    }

    String getTitle() {
        return title;
    }

    @Override
    public String toString() {
        return title;
    }
}

class Theater {
    private final String name, city;
    private final List<Screen> screens = new ArrayList<>();

    Theater(String name, String city) {
        this.name = name;
        this.city = city;
        screens.add(new Screen("S1", 50));
    }

    Show addShow(Movie movie, LocalDateTime time, double basePrice) {
        return screens.get(0).addShow(movie, time, basePrice);
    }

    String getCity() {
        return city;
    }

    List<Screen> getScreens() {
        return screens;
    }
}

class Screen {
    private final String id;
    private final int capacity;
    private final List<Show> shows = new ArrayList<>();

    Screen(String id, int capacity) {
        this.id = id;
        this.capacity = capacity;
    }

    Show addShow(Movie movie, LocalDateTime time, double basePrice) {
        Show show = new Show(UUID.randomUUID().toString().substring(0, 6), this, movie, time, basePrice);
        shows.add(show);
        return show;
    }

    String getId() {
        return id;
    }
    
    int getCapacity() {
        return capacity;
    }

    List<Show> getShows() {
        return shows;
    }
}

class Show {
    private final String id;
    private final Screen screen;
    private final Movie movie;
    private final LocalDateTime time;
    private final double basePrice;
    private final List<Seat> seats = new ArrayList<>();  // Each show has its own seats
    private final ReentrantReadWriteLock lock = new ReentrantReadWriteLock();

    Show(String id, Screen screen, Movie movie, LocalDateTime time, double basePrice) {
        this.id = id;
        this.screen = screen;
        this.movie = movie;
        this.time = time;
        this.basePrice = basePrice;
        
        // Create independent seat instances for this show
        int capacity = screen.getCapacity();
        for (int i = 1; i <= capacity; i++) {
            SeatType type = i <= 10 ? SeatType.REGULAR : i <= 30 ? SeatType.PREMIUM : SeatType.RECLINER;
            seats.add(SeatFactory.create(screen.getId() + "-" + i, type));
        }
    }

    List<Seat> getAvailableSeats() {
        lock.readLock().lock();
        try {
            return seats.stream()
                    .filter(s -> s.getStatus() == SeatStatus.AVAILABLE)
                    .toList();
        } finally {
            lock.readLock().unlock();
        }
    }

    boolean lockSeats(List<Seat> seats, int timeoutSec) {
        lock.writeLock().lock();
        try {
            if (seats.stream().anyMatch(s -> !s.lock())) {
                releaseSeats(seats);
                return false;
            }
            // Auto-expire lock
            new Timer(true).schedule(new TimerTask() {
                @Override
                public void run() {
                    releaseSeats(seats);
                }
            }, timeoutSec * 1000L);
            return true;
        } finally {
            lock.writeLock().unlock();
        }
    }

    void confirmSeats(List<Seat> seats) {
        lock.writeLock().lock();
        try {
            seats.forEach(Seat::book);
        } finally {
            lock.writeLock().unlock();
        }
    }

    void releaseSeats(List<Seat> seats) {
        lock.writeLock().lock();
        try {
            seats.forEach(Seat::release);
        } finally {
            lock.writeLock().unlock();
        }
    }

    Movie getMovie() {
        return movie;
    }

    LocalDateTime getTime() {
        return time;
    }

    double getBasePrice() {
        return basePrice;
    }

    @Override
    public String toString() {
        return movie + " @ " + time.toLocalTime();
    }
}

class User {
    private final String id, name;

    User(String id, String name) {
        this.id = id;
        this.name = name;
    }

    String getName() {
        return name;
    }
}

/* ==================== AGGREGATE: Booking ==================== */
class Booking {
    private final String id;
    private final User user;
    private final Show show;
    private final List<Seat> seats;
    private final double amount;
    private BookingStatus status;
    private Ticket ticket;

    Booking(String id, User user, Show show, List<Seat> seats) {
        this.id = id;
        this.user = user;
        this.show = show;
        this.seats = new ArrayList<>(seats);
        this.amount = seats.stream().mapToDouble(s -> s.getPrice(show.getBasePrice())).sum();
        this.status = BookingStatus.PENDING;
    }

    void confirm(Ticket t) {
        this.status = BookingStatus.CONFIRMED;
        this.ticket = t;
        show.confirmSeats(seats);
    }

    void fail() {
        this.status = BookingStatus.FAILED;
        show.releaseSeats(seats);
    }

    Ticket getTicket() {
        return ticket;
    }

    @Override
    public String toString() {
        return "Booking[" + id + ", " + amount + "]";
    }
}

class Ticket {
    private final String id;

    Ticket(String id) {
        this.id = id;
    }

    @Override
    public String toString() {
        return "Ticket#" + id;
    }
}

/* ==================== SERVICE: Singleton + Facade ==================== */
class BookingSystem {
    private static final BookingSystem INSTANCE = new BookingSystem();
    private final Map<String, Theater> theaters = new ConcurrentHashMap<>();
    private final Map<String, Booking> bookings = new ConcurrentHashMap<>();

    private BookingSystem() {
    }

    public static BookingSystem getInstance() {
        return INSTANCE;
    }

    void addTheater(Theater t) {
        theaters.put(t.hashCode() + "", t);
    }

    List<Show> searchShows(String movie, String city, java.time.LocalDate date) {
        return theaters.values().stream()
                .filter(t -> t.getCity().equalsIgnoreCase(city))
                .flatMap(t -> t.getScreens().stream())
                .flatMap(s -> s.getShows().stream())
                .filter(sh -> sh.getMovie().getTitle().contains(movie) &&
                        sh.getTime().toLocalDate().equals(date))
                .toList();
    }

    Booking createBooking(User user, Show show, List<Seat> seats) {
        if (!show.lockSeats(seats, 300))
            return null; // 5 min lock
        String id = "BKG" + System.currentTimeMillis() % 10000;
        Booking b = new Booking(id, user, show, seats);
        bookings.put(id, b);
        return b;
    }

    boolean processPayment(Booking b) {
        boolean success = Math.random() > 0.2;
        if (success)
            return true;
        b.fail();
        return false;
    }

    void confirmBooking(Booking b) {
        b.confirm(new Ticket("TKT" + b.hashCode()));
    }
}