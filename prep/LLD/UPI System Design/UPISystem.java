import java.util.*;

// Simple UPI System - Interview LLD Implementation
public class UPISystem {
    
    // ======= ENTITIES (Single Responsibility Principle) =======
    
    static class User {
        String id, name, upiId;
        
        public User(String id, String name, String upiId) {
            this.id = id; this.name = name; this.upiId = upiId;
        }
        
        public String getName() { return name; }
        public String getUpiId() { return upiId; }
    }
    
    static class Account {
        String accountId, userId;
        double balance;
        
        public Account(String accountId, String userId, double balance) {
            this.accountId = accountId; this.userId = userId; this.balance = balance;
        }
        
        public boolean debit(double amount) {
            if (balance >= amount) {
                balance -= amount;
                return true;
            }
            return false;
        }
        
        public void credit(double amount) {
            balance += amount;
        }
        
        public double getBalance() { return balance; }
    }
    
    static class Transaction {
        String txnId, fromUpi, toUpi;
        double amount;
        String status = "PENDING";
        
        public Transaction(String txnId, String fromUpi, String toUpi, double amount) {
            this.txnId = txnId; this.fromUpi = fromUpi; this.toUpi = toUpi; this.amount = amount;
        }
        
        public void setStatus(String status) { this.status = status; }
        public String getTxnId() { return txnId; }
        public double getAmount() { return amount; }
        public String getStatus() { return status; }
    }

    // ======= FACTORY PATTERN - Transaction Creation =======
    
    static class TransactionFactory {
        private static int counter = 1000;
        
        public static Transaction createTransaction(String from, String to, double amount) {
            Transaction txn = new Transaction("TXN" + (++counter), from, to, amount);
            return txn;
        }
    }
    
    // ======= STRATEGY PATTERN - Payment Processing =======
    
    interface PaymentStrategy {
        boolean processPayment(Account from, Account to, double amount);
    }
    
    static class ImmediatePayment implements PaymentStrategy {
        public boolean processPayment(Account from, Account to, double amount) {
            if (from.debit(amount)) {
                to.credit(amount);
                return true;
            }
            return false;
        }
    }
    
    static class ScheduledPayment implements PaymentStrategy {
        private List<String> scheduledTxns = new ArrayList<>();
        
        public boolean processPayment(Account from, Account to, double amount) {
            scheduledTxns.add("Scheduled: ₹" + amount);
            System.out.println("Payment scheduled for later processing");
            return true;
        }
    }
    
    
    
    // ======= OBSERVER PATTERN - Notifications =======
    
    interface NotificationObserver {
        void notify(Transaction txn, String userName);
    }
    
    static class SMSObserver implements NotificationObserver {
        public void notify(Transaction txn, String userName) {
            System.out.println("📱 SMS: " + userName + " - ₹" + txn.getAmount() + " " + txn.getStatus());
        }
    }
    
    static class EmailObserver implements NotificationObserver {
        public void notify(Transaction txn, String userName) {
            System.out.println("📧 Email: Transaction " + txn.getTxnId() + " " + txn.getStatus());
            
        }
    }
    
    static class NotificationService {
        private List<NotificationObserver> observers = new ArrayList<>();
        
        public void addObserver(NotificationObserver observer) {
            observers.add(observer);
        }
        
        public void notifyAll(Transaction txn, String userName) {
            for (NotificationObserver observer : observers) {
                observer.notify(txn, userName);
            }
        }
    }
    
    // ======= SINGLETON PATTERN - Configuration =======
    
    static class Config {
        private static Config instance;
        private double maxLimit = 50000;
        
        private Config() {}
        
        public static Config getInstance() {
            if (instance == null) {
                instance = new Config();
            }
            return instance;
        }
        
        public double getMaxLimit() { return maxLimit; }
    }
    
    // ======= MAIN UPI SERVICE (SOLID Principles Implementation) =======
    
    static class UPIService {
        private Map<String, User> users = new HashMap<>();
        private Map<String, Account> accounts = new HashMap<>();
        private PaymentStrategy paymentStrategy = new ImmediatePayment(); // Strategy Pattern
        private NotificationService notificationService = new NotificationService(); // Observer Pattern
        private Config config = Config.getInstance(); // Singleton Pattern
        
        public UPIService() {
            // Observer Pattern - Setup notifications
            notificationService.addObserver(new SMSObserver());
            notificationService.addObserver(new EmailObserver());
        }
        
        // Single Responsibility - User registration
        public void registerUser(User user, Account account) {
            users.put(user.getUpiId(), user);
            accounts.put(user.getUpiId(), account);
        }
        
        // Single Responsibility - Process payments
        public Transaction transfer(String fromUpi, String toUpi, double amount) {
            // Validation
            if (amount > config.getMaxLimit()) {
                throw new RuntimeException("Amount exceeds limit");
            }
            
            // Factory Pattern - Create transaction
            Transaction txn = TransactionFactory.createTransaction(fromUpi, toUpi, amount);
            
            Account fromAcc = accounts.get(fromUpi);
            Account toAcc = accounts.get(toUpi);
            
            // Strategy Pattern - Process payment
            boolean success = paymentStrategy.processPayment(fromAcc, toAcc, amount);
            txn.setStatus(success ? "SUCCESS" : "FAILED");
            
            // Observer Pattern - Send notifications
            User fromUser = users.get(fromUpi);
            notificationService.notifyAll(txn, fromUser.getName());
            
            return txn;
        }
        
        // Liskov Substitution - Can swap strategies
        public void setStrategy(PaymentStrategy strategy) {
            this.paymentStrategy = strategy;
        }
        
        public Account getAccount(String upiId) {
            return accounts.get(upiId);
        }
    }
    
    // ======= DEMO MAIN METHOD =======
    
    public static void main(String[] args) {
        System.out.println("=== UPI System Demo ===");
        
        UPIService upi = new UPIService();
        
        // Create users
        User alice = new User("U1", "Alice", "alice@paytm");
        Account aliceAcc = new Account("A1", "U1", 10000);
        
        User bob = new User("U2", "Bob", "bob@phonepe");
        Account bobAcc = new Account("A2", "U2", 5000);
        
        upi.registerUser(alice, aliceAcc);
        upi.registerUser(bob, bobAcc);
        
        System.out.println("Initial - Alice: ₹" + aliceAcc.getBalance() + ", Bob: ₹" + bobAcc.getBalance());
        
        // Strategy Pattern Demo - Immediate Payment
        System.out.println("\n--- Immediate Payment Strategy ---");
        Transaction txn1 = upi.transfer("alice@paytm", "bob@phonepe", 2000);
        System.out.println("Transaction: " + txn1.getTxnId() + " - " + txn1.getStatus());
        
        // Strategy Pattern Demo - Scheduled Payment
        System.out.println("\n--- Scheduled Payment Strategy ---");
        upi.setStrategy(new ScheduledPayment());
        Transaction txn2 = upi.transfer("bob@phonepe", "alice@paytm", 1000);
        System.out.println("Transaction: " + txn2.getTxnId() + " - " + txn2.getStatus());
        
        System.out.println("\nFinal - Alice: ₹" + upi.getAccount("alice@paytm").getBalance() + 
                          ", Bob: ₹" + upi.getAccount("bob@phonepe").getBalance());
        
        // Singleton Pattern Demo
        System.out.println("\nSingleton Config - Max Limit: ₹" + Config.getInstance().getMaxLimit());
        
    }
}
