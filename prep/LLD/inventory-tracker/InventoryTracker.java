import java.util.*;
import java.util.concurrent.*;

// ============= OBSERVER PATTERN: Alert System =============
// Interface for stock alert observers
interface StockAlertObserver {
    void onLowStock(String productId, String warehouseId, int currentStock, int threshold);
}

// Email alert implementation
class EmailAlertObserver implements StockAlertObserver {
    @Override
    public void onLowStock(String productId, String warehouseId, int currentStock, int threshold) {
        System.out.println("[EMAIL] Alert: Product " + productId + " in warehouse " + warehouseId +
                " is low. Stock: " + currentStock + ", Threshold: " + threshold);
    }
}

// SMS alert implementation
class SMSAlertObserver implements StockAlertObserver {
    @Override
    public void onLowStock(String productId, String warehouseId, int currentStock, int threshold) {
        System.out.println("[SMS] Alert: Product " + productId + " stock low in " + warehouseId);
    }
}

// ============= STRATEGY PATTERN: Stock Update Strategies =============
// Interface for different stock update strategies
interface StockUpdateStrategy {
    boolean updateStock(int currentStock, int quantity);
}

// Add stock strategy
class AddStockStrategy implements StockUpdateStrategy {
    @Override
    public boolean updateStock(int currentStock, int quantity) {
        return quantity > 0; // Simple validation
    }
}

// Remove stock strategy with validation
class RemoveStockStrategy implements StockUpdateStrategy {
    @Override
    public boolean updateStock(int currentStock, int quantity) {
        return currentStock >= quantity && quantity > 0;
    }
}

// ============= CORE DOMAIN MODELS =============
// Product entity - follows Single Responsibility Principle
class Product {
    private final String id;
    private final String name;
    private final int alertThreshold;

    public Product(String id, String name, int alertThreshold) {
        this.id = id;
        this.name = name;
        this.alertThreshold = alertThreshold;
    }

    public String getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public int getAlertThreshold() {
        return alertThreshold;
    }
}

// Warehouse entity
class Warehouse {
    private final String id;
    private final String location;
    // Thread-safe storage for concurrent updates
    private final ConcurrentHashMap<String, Integer> productStock;

    public Warehouse(String id, String location) {
        this.id = id;
        this.location = location;
        this.productStock = new ConcurrentHashMap<>();
    }

    public String getId() {
        return id;
    }

    public String getLocation() {
        return location;
    }

    public int getStock(String productId) {
        return productStock.getOrDefault(productId, 0);
    }

    public void setStock(String productId, int quantity) {
        productStock.put(productId, quantity);
    }

    public Map<String, Integer> getAllStock() {
        return new HashMap<>(productStock);
    }
}

// ============= SINGLETON PATTERN: Inventory Manager =============
// Central inventory management system - Singleton ensures single source of
// truth
class InventoryManager {
    private static InventoryManager instance;
    private final Map<String, Product> products;
    private final Map<String, Warehouse> warehouses;
    private final List<StockAlertObserver> observers; // Observer list

    // Private constructor for Singleton
    private InventoryManager() {
        this.products = new ConcurrentHashMap<>();
        this.warehouses = new ConcurrentHashMap<>();
        this.observers = new CopyOnWriteArrayList<>();
    }

    // Singleton instance getter - Thread-safe lazy initialization
    public static synchronized InventoryManager getInstance() {
        if (instance == null) {
            instance = new InventoryManager();
        }
        return instance;
    }

    // Observer pattern: Register observers
    public void addObserver(StockAlertObserver observer) {
        observers.add(observer);
    }

    // Observer pattern: Notify all observers
    private void notifyObservers(String productId, String warehouseId, int currentStock, int threshold) {
        for (StockAlertObserver observer : observers) {
            observer.onLowStock(productId, warehouseId, currentStock, threshold);
        }
    }

    // Add product to system
    public void addProduct(Product product) {
        products.put(product.getId(), product);
    }

    // Add warehouse to system
    public void addWarehouse(Warehouse warehouse) {
        warehouses.put(warehouse.getId(), warehouse);
    }

    // Strategy Pattern: Update stock with different strategies
    public boolean updateStock(String productId, String warehouseId, int quantity,
            StockUpdateStrategy strategy) {
        Warehouse warehouse = warehouses.get(warehouseId);
        Product product = products.get(productId);

        if (warehouse == null || product == null) {
            return false;
        }

        int currentStock = warehouse.getStock(productId);

        // Use strategy to validate update
        if (!strategy.updateStock(currentStock, Math.abs(quantity))) {
            return false;
        }

        // Perform the update
        int newStock = currentStock + quantity;
        warehouse.setStock(productId, newStock);

        // Check threshold and notify observers if low
        if (newStock < product.getAlertThreshold()) {
            notifyObservers(productId, warehouseId, newStock, product.getAlertThreshold());
        }

        return true;
    }

    // Check if order can be fulfilled
    public boolean checkAvailability(String productId, String warehouseId, int requiredQuantity) {
        Warehouse warehouse = warehouses.get(warehouseId);
        if (warehouse == null)
            return false;
        return warehouse.getStock(productId) >= requiredQuantity;
    }

    // Query stock by product across all warehouses
    public Map<String, Integer> getStockByProduct(String productId) {
        Map<String, Integer> stockMap = new HashMap<>();
        for (Warehouse warehouse : warehouses.values()) {
            int stock = warehouse.getStock(productId);
            if (stock > 0) {
                stockMap.put(warehouse.getId(), stock);
            }
        }
        return stockMap;
    }

    // Query all stock in a warehouse
    public Map<String, Integer> getStockByWarehouse(String warehouseId) {
        Warehouse warehouse = warehouses.get(warehouseId);
        return warehouse != null ? warehouse.getAllStock() : new HashMap<>();
    }

    // Future feature: Transfer stock between warehouses
    public boolean transferStock(String productId, String fromWarehouseId,
            String toWarehouseId, int quantity) {
        // Remove from source using RemoveStrategy
        if (!updateStock(productId, fromWarehouseId, -quantity, new RemoveStockStrategy())) {
            return false;
        }
        // Add to destination using AddStrategy
        if (!updateStock(productId, toWarehouseId, quantity, new AddStockStrategy())) {
            // Rollback if destination update fails
            updateStock(productId, fromWarehouseId, quantity, new AddStockStrategy());
            return false;
        }
        return true;
    }
}

// ============= DEMO: Main Class =============
public class InventoryTracker {
    public static void main(String[] args) {
        // Get Singleton instance
        InventoryManager manager = InventoryManager.getInstance();

        // Register observers (Observer Pattern)
        manager.addObserver(new EmailAlertObserver());
        manager.addObserver(new SMSAlertObserver());

        // Create products
        Product laptop = new Product("P001", "Laptop", 10);
        Product phone = new Product("P002", "Phone", 15);
        manager.addProduct(laptop);
        manager.addProduct(phone);

        // Create warehouses
        Warehouse mumbai = new Warehouse("W001", "Mumbai");
        Warehouse delhi = new Warehouse("W002", "Delhi");
        manager.addWarehouse(mumbai);
        manager.addWarehouse(delhi);

        // Add stock using Strategy Pattern
        System.out.println("=== Adding Initial Stock ===");
        manager.updateStock("P001", "W001", 50, new AddStockStrategy());
        manager.updateStock("P002", "W001", 20, new AddStockStrategy());
        manager.updateStock("P001", "W002", 30, new AddStockStrategy());

        // Check availability
        System.out.println("\n=== Checking Availability ===");
        System.out.println("Can fulfill order (P001, W001, 25): " +
                manager.checkAvailability("P001", "W001", 25));

        // Remove stock - triggers alert when low
        System.out.println("\n=== Removing Stock (Will Trigger Alert) ===");
        manager.updateStock("P001", "W001", -45, new RemoveStockStrategy());

        // Query stock by product
        System.out.println("\n=== Stock by Product P001 ===");
        System.out.println(manager.getStockByProduct("P001"));

        // Query stock by warehouse
        System.out.println("\n=== Stock in Warehouse W001 ===");
        System.out.println(manager.getStockByWarehouse("W001"));

        // Transfer stock between warehouses
        System.out.println("\n=== Transferring Stock ===");
        boolean transferred = manager.transferStock("P001", "W002", "W001", 10);
        System.out.println("Transfer successful: " + transferred);
        System.out.println("W001 stock after transfer: " + manager.getStockByWarehouse("W001"));
        System.out.println("W002 stock after transfer: " + manager.getStockByWarehouse("W002"));
    }
}
