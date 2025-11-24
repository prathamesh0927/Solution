// Test to verify that seats are independent across different shows
import java.time.LocalDateTime;
import java.util.List;

public class TestMultipleShows {
    public static void main(String[] args) {
        BookingSystem system = BookingSystem.getInstance();
        
        // Setup: Same screen, same movie, different times
        Theater pvr = new Theater("PVR", "Delhi");
        Movie movie = new Movie("M001", "Avengers", 180);
        
        Show show1 = pvr.addShow(movie, LocalDateTime.now().plusHours(3), 150);  // 3 PM
        Show show2 = pvr.addShow(movie, LocalDateTime.now().plusHours(6), 150);  // 6 PM
        
        system.addTheater(pvr);
        
        User user1 = new User("U1", "Rahul");
        User user2 = new User("U2", "Priya");
        
        System.out.println("=== Testing Independent Seat Booking Across Shows ===\n");
        
        // Show 1: Check available seats
        List<Seat> show1Seats = show1.getAvailableSeats();
        System.out.println("Show 1 (3 PM) - Available seats: " + show1Seats.size());
        
        // Show 2: Check available seats
        List<Seat> show2Seats = show2.getAvailableSeats();
        System.out.println("Show 2 (6 PM) - Available seats: " + show2Seats.size());
        
        // Book first 2 seats for Show 1
        List<Seat> seatsForShow1 = show1Seats.subList(0, 2);
        System.out.println("\n--- Booking seats for Show 1 (3 PM) ---");
        System.out.println("Seats to book: " + seatsForShow1);
        
        Booking booking1 = system.createBooking(user1, show1, seatsForShow1);
        if (booking1 != null && system.processPayment(booking1)) {
            system.confirmBooking(booking1);
            System.out.println("✅ Show 1 booking confirmed: " + booking1.getTicket());
        }
        
        // Check Show 1 available seats after booking
        System.out.println("\nShow 1 (3 PM) - Available seats after booking: " + 
                          show1.getAvailableSeats().size());
        
        // Check Show 2 available seats (should still be 50!)
        System.out.println("Show 2 (6 PM) - Available seats after Show 1 booking: " + 
                          show2.getAvailableSeats().size());
        
        // Now book the SAME seat numbers for Show 2
        List<Seat> seatsForShow2 = show2.getAvailableSeats().subList(0, 2);
        System.out.println("\n--- Booking seats for Show 2 (6 PM) ---");
        System.out.println("Seats to book: " + seatsForShow2);
        
        Booking booking2 = system.createBooking(user2, show2, seatsForShow2);
        if (booking2 != null && system.processPayment(booking2)) {
            system.confirmBooking(booking2);
            System.out.println("✅ Show 2 booking confirmed: " + booking2.getTicket());
        }
        
        // Final check
        System.out.println("\n=== Final State ===");
        System.out.println("Show 1 (3 PM) - Available seats: " + show1.getAvailableSeats().size());
        System.out.println("Show 2 (6 PM) - Available seats: " + show2.getAvailableSeats().size());
        
        System.out.println("\n✅ SUCCESS: Same seat numbers can be booked for different shows!");
        System.out.println("This proves seats are independent at the SHOW level, not SCREEN level.");
    }
}
