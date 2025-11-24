import java.time.*;
import java.util.*;

// Comprehensive Parking Lot System - Interview LLD Implementation
public class ParkingLotSystem {
    
    // ======= ENTITIES (Single Responsibility Principle) =======
    
    static class Vehicle {
        String licensePlate, ownerName;
        VehicleType type;
        LocalDateTime entryTime;
        
        public Vehicle(String licensePlate, String ownerName, VehicleType type) {
            this.licensePlate = licensePlate;
            this.ownerName = ownerName;
            this.type = type;
            this.entryTime = LocalDateTime.now();
        }
        
        public String getLicensePlate() { return licensePlate; }
        public String getOwnerName() { return ownerName; }
        public VehicleType getType() { return type; }
        public LocalDateTime getEntryTime() { return entryTime; }
    }
    
    enum VehicleType { CAR, MOTORCYCLE, TRUCK }
    
    static class ParkingSpot {
        String spotId;
        VehicleType spotType;
        boolean isOccupied;
        Vehicle parkedVehicle;
        
        public ParkingSpot(String spotId, VehicleType spotType) {
            this.spotId = spotId;
            this.spotType = spotType;
            this.isOccupied = false;
        }
        
        public boolean canAccommodate(VehicleType vehicleType) {
            return !isOccupied && this.spotType == vehicleType;
        }
        
        public void parkVehicle(Vehicle vehicle) {
            this.parkedVehicle = vehicle;
            this.isOccupied = true;
        }
        
        public Vehicle removeVehicle() {
            Vehicle temp = parkedVehicle;
            parkedVehicle = null;
            isOccupied = false;
            return temp;
        }
        
        public String getSpotId() { return spotId; }
        public boolean isOccupied() { return isOccupied; }
        public Vehicle getParkedVehicle() { return parkedVehicle; }
    }
    
    static class ParkingTicket {
        String ticketId, spotId, licensePlate;
        LocalDateTime entryTime;
        double parkingFee;
        String status = "ACTIVE";
        
        public ParkingTicket(String ticketId, String spotId, String licensePlate) {
            this.ticketId = ticketId;
            this.spotId = spotId;
            this.licensePlate = licensePlate;
            this.entryTime = LocalDateTime.now();
        }
        
        public void setFee(double fee) { this.parkingFee = fee; }
        public void setStatus(String status) { this.status = status; }
        public String getTicketId() { return ticketId; }
        public double getFee() { return parkingFee; }
        public String getStatus() { return status; }
        public LocalDateTime getEntryTime() { return entryTime; }
    }
    
    // ======= FACTORY PATTERN - Vehicle and Ticket Creation =======
    
    static class VehicleFactory {
        public static Vehicle createVehicle(VehicleType type, String licensePlate, String ownerName) {
            return new Vehicle(licensePlate, ownerName, type);
        }
    }
    
    static class TicketFactory {
        private static int counter = 1000;
        
        public static ParkingTicket createTicket(String spotId, String licensePlate) {
            return new ParkingTicket("TKT" + (++counter), spotId, licensePlate);
        }
    }
    
    // ======= STRATEGY PATTERN - Pricing Strategies =======
    
    interface PricingStrategy {
        double calculatePrice(VehicleType vehicleType, Duration parkingDuration);
    }
    
    static class HourlyPricing implements PricingStrategy {
        public double calculatePrice(VehicleType vehicleType, Duration parkingDuration) {
            double hourlyRate = vehicleType == VehicleType.TRUCK ? 10.0 : 
                               vehicleType == VehicleType.CAR ? 5.0 : 2.0;
            long hours = Math.max(1, parkingDuration.toHours());
            return hourlyRate * hours;
        }
    }
    
    static class FlatRatePricing implements PricingStrategy {
        public double calculatePrice(VehicleType vehicleType, Duration parkingDuration) {
            return vehicleType == VehicleType.TRUCK ? 25.0 : 
                   vehicleType == VehicleType.CAR ? 15.0 : 8.0;
        }
    }
    
    // ======= OBSERVER PATTERN - Notifications =======
    
    interface ParkingObserver {
        void notify(String event, ParkingTicket ticket, String ownerName);
    }
    
    static class SMSObserver implements ParkingObserver {
        public void notify(String event, ParkingTicket ticket, String ownerName) {
            System.out.println("📱 SMS: " + ownerName + " - " + event + " ₹" + ticket.getFee());
        }
    }
    
    static class EmailObserver implements ParkingObserver {
        public void notify(String event, ParkingTicket ticket, String ownerName) {
            System.out.println("📧 Email: Ticket " + ticket.getTicketId() + " " + event);
        }
    }
    
    static class NotificationService {
        private List<ParkingObserver> observers = new ArrayList<>();
        
        public void addObserver(ParkingObserver observer) {
            observers.add(observer);
        }
        
        public void notifyAll(String event, ParkingTicket ticket, String ownerName) {
            for (ParkingObserver observer : observers) {
                observer.notify(event, ticket, ownerName);
            }
        }
    }
    
    // ======= SINGLETON PATTERN - Configuration =======
    
    static class Config {
        private static Config instance;
        private Map<VehicleType, Integer> maxCapacity = new HashMap<>();
        private PricingStrategy defaultPricing = new HourlyPricing();
        
        private Config() {
            maxCapacity.put(VehicleType.CAR, 50);
            maxCapacity.put(VehicleType.MOTORCYCLE, 20);
            maxCapacity.put(VehicleType.TRUCK, 10);
        }
        
        public static Config getInstance() {
            if (instance == null) {
                instance = new Config();
            }
            return instance;
        }
        
        public int getMaxCapacity(VehicleType type) { return maxCapacity.get(type); }
        public PricingStrategy getDefaultPricing() { return defaultPricing; }
        public void setPricingStrategy(PricingStrategy strategy) { this.defaultPricing = strategy; }
    }
    
    // ======= MAIN PARKING LOT SERVICE =======
    
    static class ParkingLotService {
        private List<ParkingSpot> spots = new ArrayList<>();
        private Map<String, ParkingTicket> activeTickets = new HashMap<>();
        private PricingStrategy pricingStrategy;
        private NotificationService notificationService = new NotificationService();
        
        public ParkingLotService(int carSpots, int motorcycleSpots, int truckSpots) {
            this.pricingStrategy = Config.getInstance().getDefaultPricing();
            
            // Add observers
            notificationService.addObserver(new SMSObserver());
            notificationService.addObserver(new EmailObserver());
            
            // Initialize spots
            initializeSpots(carSpots, motorcycleSpots, truckSpots);
        }
        
        private void initializeSpots(int carSpots, int motorcycleSpots, int truckSpots) {
            // Car spots
            for (int i = 1; i <= carSpots; i++) {
                spots.add(new ParkingSpot("C" + String.format("%03d", i), VehicleType.CAR));
            }
            // Motorcycle spots
            for (int i = 1; i <= motorcycleSpots; i++) {
                spots.add(new ParkingSpot("M" + String.format("%03d", i), VehicleType.MOTORCYCLE));
            }
            // Truck spots
            for (int i = 1; i <= truckSpots; i++) {
                spots.add(new ParkingSpot("T" + String.format("%03d", i), VehicleType.TRUCK));
            }
        }
        
        public ParkingTicket parkVehicle(VehicleType vehicleType, String licensePlate, String ownerName) {
            // Find available spot
            for (ParkingSpot spot : spots) {
                if (spot.canAccommodate(vehicleType)) {
                    // Create vehicle using Factory
                    Vehicle vehicle = VehicleFactory.createVehicle(vehicleType, licensePlate, ownerName);
                    
                    // Park vehicle
                    spot.parkVehicle(vehicle);
                    
                    // Create ticket using Factory
                    ParkingTicket ticket = TicketFactory.createTicket(spot.getSpotId(), licensePlate);
                    activeTickets.put(ticket.getTicketId(), ticket);
                    
                    // Notify observers
                    notificationService.notifyAll("PARKED", ticket, ownerName);
                    
                    return ticket;
                }
            }
            
            System.out.println("❌ No available spots for " + vehicleType);
            return null;
        }
        
        public double exitVehicle(String ticketId) {
            ParkingTicket ticket = activeTickets.get(ticketId);
            if (ticket == null) {
                System.out.println("❌ Invalid ticket: " + ticketId);
                return 0.0;
            }
            
            // Find and remove vehicle from spot
            for (ParkingSpot spot : spots) {
                if (spot.isOccupied() && spot.getSpotId().equals(ticket.spotId)) {
                    Vehicle vehicle = spot.removeVehicle();
                    
                    // Calculate parking fee using Strategy pattern
                    Duration parkingDuration = Duration.between(ticket.getEntryTime(), LocalDateTime.now());
                    double fee = pricingStrategy.calculatePrice(vehicle.getType(), parkingDuration);
                    
                    // Update ticket
                    ticket.setFee(fee);
                    ticket.setStatus("COMPLETED");
                    activeTickets.remove(ticketId);
                    
                    // Notify observers
                    notificationService.notifyAll("EXITED", ticket, vehicle.getOwnerName());
                    
                    return fee;
                }
            }
            
            return 0.0;
        }
        
        public void setPricingStrategy(PricingStrategy strategy) {
            this.pricingStrategy = strategy;
        }
        
        public void displayStatus() {
            System.out.println("\n🅿️ Parking Lot Status:");
            for (VehicleType type : VehicleType.values()) {
                long available = spots.stream().filter(s -> !s.isOccupied() && s.spotType == type).count();
                long occupied = spots.stream().filter(s -> s.isOccupied() && s.spotType == type).count();
                System.out.println(type + " - Available: " + available + ", Occupied: " + occupied);
            }
            System.out.println("Active Tickets: " + activeTickets.size());
        }
    }
    
    // ======= DEMO - Shows All Patterns In Action =======
    
    public static void main(String[] args) {
        System.out.println("🚗 Parking Lot System Demo - Design Patterns Showcase");
        System.out.println("=" .repeat(60));
        
        // Initialize parking lot
        ParkingLotService parkingLot = new ParkingLotService(5, 3, 2);
        
        // Test parking - Factory + Observer patterns
        System.out.println("\n🅿️ Parking Vehicles:");
        ParkingTicket ticket1 = parkingLot.parkVehicle(VehicleType.CAR, "ABC123", "John Doe");
        ParkingTicket ticket2 = parkingLot.parkVehicle(VehicleType.MOTORCYCLE, "XYZ789", "Jane Smith");
        ParkingTicket ticket3 = parkingLot.parkVehicle(VehicleType.TRUCK, "TRUCK01", "Bob Wilson");
        
        // Display status
        parkingLot.displayStatus();
        
        // Test Strategy pattern - Change pricing
        System.out.println("\n💰 Switching to Flat Rate Pricing...");
        parkingLot.setPricingStrategy(new FlatRatePricing());
        
        // Test exit - Strategy + Observer patterns
        System.out.println("\n🚙 Vehicle Exit:");
        if (ticket1 != null) parkingLot.exitVehicle(ticket1.getTicketId());
        if (ticket2 != null) parkingLot.exitVehicle(ticket2.getTicketId());
        
        // Final status
        parkingLot.displayStatus();
        
        System.out.println("\n✅ Demo completed successfully!");
    }
}

/* 
🎯 DESIGN PATTERNS USED:
1. Factory Pattern - VehicleFactory & TicketFactory create objects
2. Strategy Pattern - HourlyPricing vs FlatRatePricing strategies  
3. Observer Pattern - SMS & Email notifications for parking events
4. Singleton Pattern - Config class for system configuration
5. SOLID Principles - Each class has single responsibility

📝 INTERVIEW EXPLANATION:
"This parking lot uses Factory for object creation, Strategy for flexible pricing, 
Observer for real-time notifications, Singleton for configuration, and follows 
SOLID principles with focused, extensible classes."
*/
