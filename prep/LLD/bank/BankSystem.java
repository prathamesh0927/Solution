import java.util.*;

// Bank Management System - Interview LLD Implementation
public class BankSystem {
    
    // ======= ENTITIES (Single Responsibility Principle) =======
    
    static class Customer {
        String id, name, email;
        
        public Customer(String id, String name, String email) {
            this.id = id; this.name = name; this.email = email;
        }
        
        public String getName() { return name; }
        public String getId() { return id; }
    }
    
    static class Account {
        String accountNo, customerId, type;
        double balance, minBalance;
        
        public Account(String accountNo, String customerId, String type, double balance, double minBalance) {
            this.accountNo = accountNo; this.customerId = customerId; this.type = type;
            this.balance = balance; this.minBalance = minBalance;
        }
        
        public boolean withdraw(double amount) {
            if (balance - amount >= minBalance) {
                balance -= amount;
                return true;
            }
            return false;
        }
        
        public void deposit(double amount) {
            balance += amount;
        }
        
        public double getBalance() { return balance; }
        public String getAccountNo() { return accountNo; }
    }
    
    static class Transaction {
        String txnId, type, accountNo;
        double amount;
        String status = "SUCCESS";
        
        public Transaction(String txnId, String type, String accountNo, double amount) {
            this.txnId = txnId; this.type = type; this.accountNo = accountNo; this.amount = amount;
        }
        
        public String getTxnId() { return txnId; }
        public String getType() { return type; }
        public double getAmount() { return amount; }
    }

    // ======= FACTORY PATTERN - Account Creation =======
    
    static class AccountFactory {
        private static int counter = 1000;
        
        public static Account createSavingsAccount(String customerId) {
            return new Account("SAV" + (++counter), customerId, "SAVINGS", 0.0, 1000.0);
        }
        
        public static Account createCurrentAccount(String customerId) {
            return new Account("CUR" + (++counter), customerId, "CURRENT", 0.0, 0.0);
        }
    }
    
    // ======= STRATEGY PATTERN - Transaction Processing =======
    
    interface TransactionStrategy {
        boolean execute(Account account, double amount, BankService service);
    }
    
    static class DepositStrategy implements TransactionStrategy {
        public boolean execute(Account account, double amount, BankService service) {
            account.deposit(amount);
            Transaction txn = new Transaction("TXN" + System.currentTimeMillis(), "DEPOSIT", account.getAccountNo(), amount);
            service.notifyTransaction(txn, account.customerId);
            return true;
        }
    }
    
    static class WithdrawStrategy implements TransactionStrategy {
        public boolean execute(Account account, double amount, BankService service) {
            if (account.withdraw(amount)) {
                Transaction txn = new Transaction("TXN" + System.currentTimeMillis(), "WITHDRAW", account.getAccountNo(), amount);
                service.notifyTransaction(txn, account.customerId);
                return true;
            }
            return false;
        }
    }
    
    // ======= OBSERVER PATTERN - Notifications =======
    
    interface NotificationObserver {
        void notify(Transaction txn, String customerName);
    }
    
    static class SMSObserver implements NotificationObserver {
        public void notify(Transaction txn, String customerName) {
            System.out.println("📱 SMS: " + customerName + " - " + txn.getType() + " ₹" + txn.getAmount());
        }
    }
    
    static class EmailObserver implements NotificationObserver {
        public void notify(Transaction txn, String customerName) {
            System.out.println("📧 Email: " + txn.getTxnId() + " - " + txn.getType() + " completed");
        }
    }
    
    static class NotificationService {
        private List<NotificationObserver> observers = new ArrayList<>();
        
        public void addObserver(NotificationObserver observer) {
            observers.add(observer);
        }
        
        public void notifyAll(Transaction txn, String customerName) {
            for (NotificationObserver observer : observers) {
                observer.notify(txn, customerName);
            }
        }
    }
    
    // ======= MAIN SERVICE (Dependency Inversion Principle) =======
    
    static class BankService {
        private Map<String, Customer> customers = new HashMap<>();
        private Map<String, Account> accounts = new HashMap<>();
        private NotificationService notificationService = new NotificationService();
        
        public BankService() {
            // Setup observers
            notificationService.addObserver(new SMSObserver());
            notificationService.addObserver(new EmailObserver());
        }
        
        public void addCustomer(Customer customer) {
            customers.put(customer.getId(), customer);
        }
        
        public String createSavingsAccount(String customerId) {
            Account account = AccountFactory.createSavingsAccount(customerId);
            accounts.put(account.getAccountNo(), account);
            return account.getAccountNo();
        }
        
        public String createCurrentAccount(String customerId) {
            Account account = AccountFactory.createCurrentAccount(customerId);
            accounts.put(account.getAccountNo(), account);
            return account.getAccountNo();
        }
        
        public boolean processTransaction(String accountNo, String type, double amount) {
            Account account = accounts.get(accountNo);
            if (account == null) return false;
            
            TransactionStrategy strategy = getStrategy(type);
            return strategy.execute(account, amount, this);
        }
        
        private TransactionStrategy getStrategy(String type) {
            switch (type) {
                case "DEPOSIT": return new DepositStrategy();
                case "WITHDRAW": return new WithdrawStrategy();
                default: return new DepositStrategy();
            }
        }
        
        public void notifyTransaction(Transaction txn, String customerId) {
            Customer customer = customers.get(customerId);
            notificationService.notifyAll(txn, customer.getName());
        }
        
        public double getBalance(String accountNo) {
            Account account = accounts.get(accountNo);
            return account != null ? account.getBalance() : 0.0;
        }
    }
    
    // ======= DEMO =======
    
    public static void main(String[] args) {
        System.out.println("=== Bank Management System Demo ===\n");
        
        BankService bank = new BankService();
        
        // Create customers
        Customer c1 = new Customer("CUST001", "John Doe", "john@email.com");
        Customer c2 = new Customer("CUST002", "Jane Smith", "jane@email.com");
        
        bank.addCustomer(c1);
        bank.addCustomer(c2);
        
        // Create accounts using Factory Pattern
        String savingsAcc = bank.createSavingsAccount("CUST001");
        String currentAcc = bank.createCurrentAccount("CUST002");
        
        System.out.println("✅ Created accounts: " + savingsAcc + ", " + currentAcc + "\n");
        
        // Process transactions using Strategy Pattern
        System.out.println("💰 Processing Transactions:");
        bank.processTransaction(savingsAcc, "DEPOSIT", 5000.0);
        bank.processTransaction(currentAcc, "DEPOSIT", 10000.0);
        bank.processTransaction(savingsAcc, "WITHDRAW", 2000.0);
        
        System.out.println("\n💳 Final Balances:");
        System.out.println(savingsAcc + ": ₹" + bank.getBalance(savingsAcc));
        System.out.println(currentAcc + ": ₹" + bank.getBalance(currentAcc));
        
        System.out.println("\n📊 Design Patterns Used:");
        System.out.println("• Factory Pattern: AccountFactory");
        System.out.println("• Strategy Pattern: TransactionStrategy");
        System.out.println("• Observer Pattern: NotificationService");
        System.out.println("• SOLID Principles: SRP, OCP, DIP implemented");
    }
}
