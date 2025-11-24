import java.util.*;

// STRATEGY PATTERN: Different payment strategies
interface PaymentStrategy {
    boolean processPayment(double amount);
}

class CreditCardPayment implements PaymentStrategy {
    public boolean processPayment(double amount) { return amount > 0; }
}

class UPIPayment implements PaymentStrategy {
    public boolean processPayment(double amount) { return amount > 0 && amount < 100000; }
}

// OBSERVER PATTERN: Order status notifications
interface OrderObserver {
    void onOrderStatusChange(Order order, OrderStatus status);
}

class InventoryObserver implements OrderObserver {
    public void onOrderStatusChange(Order order, OrderStatus status) {
        if(status == OrderStatus.CONFIRMED) {
            System.out.println("Inventory updated for order: " + order.orderId);
        }
    }
}

class NotificationObserver implements OrderObserver {
    public void onOrderStatusChange(Order order, OrderStatus status) {
        System.out.println("Notification sent: Order " + order.orderId + " is " + status);
    }
}

// Order Status Enum
enum OrderStatus { PENDING, CONFIRMED, SHIPPED, CANCELLED, REFUNDED }

// Domain Models
class OrderItem {
    String itemId;
    int quantity;
    double pricePerUnit;
    
    OrderItem(String itemId, int qty, double price) {
        this.itemId = itemId; this.quantity = qty; this.pricePerUnit = price;
    }
    
    double getTotal() { return quantity * pricePerUnit; }
}

class Order {
    String orderId;
    List<OrderItem> items;
    OrderStatus status;
    double totalAmount;
    double gstAmount;
    
    Order(String id) {
        this.orderId = id;
        this.items = new ArrayList<>();
        this.status = OrderStatus.PENDING;
    }
    
    // GST-compliant pricing (18% GST)
    void calculateTotal() {
        double baseAmount = items.stream().mapToDouble(OrderItem::getTotal).sum();
        this.gstAmount = baseAmount * 0.18;
        this.totalAmount = baseAmount + gstAmount;
    }
    
    void addItem(OrderItem item) { items.add(item); }

    void removeItem(OrderItem item) { items.remove(item); }
}

// SINGLETON PATTERN: Inventory Management
class InventoryManager {
    private static InventoryManager instance;
    private Map<String, Integer> stock = new HashMap<>();
    
    private InventoryManager() {
        // Initialize with sample data
        stock.put("ITEM001", 100);
        stock.put("ITEM002", 50);
        stock.put("ITEM003", 200);
    }
    
    public static synchronized InventoryManager getInstance() {
        if(instance == null) instance = new InventoryManager();
        return instance;
    }
    
    // Thread-safe inventory check and reserve
    public synchronized boolean checkAndReserve(List<OrderItem> items) {
        // Check availability first
        for(OrderItem item : items) {
            if(!stock.containsKey(item.itemId) || stock.get(item.itemId) < item.quantity) {
                return false;
            }
        }
        // Reserve items
        for(OrderItem item : items) {
            stock.put(item.itemId, stock.get(item.itemId) - item.quantity);
        }
        return true;
    }
    
    public synchronized void releaseItems(List<OrderItem> items) {
        for(OrderItem item : items) {
            stock.put(item.itemId, stock.getOrDefault(item.itemId, 0) + item.quantity);
        }
    }
}

// FACTORY PATTERN: Order creation
class OrderFactory {
    private static int orderCounter = 1000;
    
    public static Order createOrder(List<OrderItem> items) {
        Order order = new Order("ORD" + (++orderCounter));
        items.forEach(order::addItem);
        order.calculateTotal();
        return order;
    }
}

// Main Service Class (Follows Single Responsibility Principle)
class OrderProcessingService {
    private List<OrderObserver> observers = new ArrayList<>();
    private InventoryManager inventory = InventoryManager.getInstance();
    private Map<String, Order> orders = new HashMap<>();
    
    public void registerObserver(OrderObserver observer) {
        observers.add(observer);
    }
    
    private void notifyObservers(Order order, OrderStatus newStatus) {
        for(OrderObserver obs : observers) {
            obs.onOrderStatusChange(order, newStatus);
        }
    }
    
    // Main order processing flow with validation
    public synchronized String processOrder(List<OrderItem> items, PaymentStrategy paymentStrategy) {
        // Step 1: Create order using Factory
        Order order = OrderFactory.createOrder(items);
        orders.put(order.orderId, order);
        
        // Step 2: Validate inventory availability
        if(!inventory.checkAndReserve(order.items)) {
            order.status = OrderStatus.CANCELLED;
            notifyObservers(order, OrderStatus.CANCELLED);
            return "Order failed: Items not available";
        }
        
        // Step 3: Process payment using Strategy Pattern
        boolean paymentSuccess = paymentStrategy.processPayment(order.totalAmount);
        
        if(paymentSuccess) {
            order.status = OrderStatus.CONFIRMED;
            notifyObservers(order, OrderStatus.CONFIRMED);
            return "Order confirmed: " + order.orderId + " | Total: ₹" + 
                   String.format("%.2f", order.totalAmount) + " (incl. GST: ₹" + 
                   String.format("%.2f", order.gstAmount) + ")";
        } else {
            // Payment failed - release inventory
            inventory.releaseItems(order.items);
            order.status = OrderStatus.CANCELLED;
            notifyObservers(order, OrderStatus.CANCELLED);
            return "Order failed: Payment declined";
        }
    }
    
    // Ship order
    public void shipOrder(String orderId) {
        Order order = orders.get(orderId);
        if(order != null && order.status == OrderStatus.CONFIRMED) {
            order.status = OrderStatus.SHIPPED;
            notifyObservers(order, OrderStatus.SHIPPED);
        }
    }
    
    // Refund support (extensibility requirement)
    public void refundOrder(String orderId) {
        Order order = orders.get(orderId);
        if(order != null && order.status != OrderStatus.REFUNDED) {
            inventory.releaseItems(order.items);
            order.status = OrderStatus.REFUNDED;
            notifyObservers(order, OrderStatus.REFUNDED);
        }
    }
    
    public Order getOrder(String orderId) { return orders.get(orderId); }
}

// Demo class
public class OrderProcessingSystem {
    public static void main(String[] args) {
        System.out.println("=== Order Processing System Demo ===\n");
        
        // Setup service with observers
        OrderProcessingService service = new OrderProcessingService();
        service.registerObserver(new InventoryObserver());
        service.registerObserver(new NotificationObserver());
        
        // Test Case 1: Successful order with Credit Card
        System.out.println("Test 1: Successful Order");
        List<OrderItem> items1 = Arrays.asList(
            new OrderItem("ITEM001", 2, 500.0),
            new OrderItem("ITEM002", 1, 1200.0)
        );
        String result1 = service.processOrder(items1, new CreditCardPayment());
        System.out.println(result1 + "\n");
        
        // Test Case 2: Failed order - UPI limit exceeded
        System.out.println("Test 2: Payment Failure");
        List<OrderItem> items2 = Arrays.asList(
            new OrderItem("ITEM003", 1000, 150.0)
        );
        String result2 = service.processOrder(items2, new UPIPayment());
        System.out.println(result2 + "\n");
        
        // Test Case 3: Ship order
        System.out.println("Test 3: Ship Order");
        service.shipOrder("ORD1001");
        System.out.println("Order shipped\n");
        
        // Test Case 4: Refund
        System.out.println("Test 4: Refund Order");
        service.refundOrder("ORD1001");
        System.out.println("Order refunded");
        
        System.out.println("\n=== Design Patterns Used ===");
        System.out.println("1. Strategy Pattern: PaymentStrategy for different payment methods");
        System.out.println("2. Observer Pattern: Order status change notifications");
        System.out.println("3. Singleton Pattern: InventoryManager for thread-safe inventory");
        System.out.println("4. Factory Pattern: OrderFactory for order creation");
        System.out.println("\n=== SOLID Principles ===");
        System.out.println("- Single Responsibility: Each class has one purpose");
        System.out.println("- Open/Closed: Extensible via strategies and observers");
        System.out.println("- Liskov Substitution: All payment strategies are interchangeable");
        System.out.println("- Interface Segregation: Focused interfaces");
        System.out.println("- Dependency Inversion: Service depends on abstractions");
    }
}
