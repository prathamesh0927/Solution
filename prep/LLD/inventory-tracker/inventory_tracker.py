from abc import ABC, abstractmethod
from typing import Dict, List
import threading


# ============= OBSERVER PATTERN: Alert System =============
# Interface for stock alert observers
class StockAlertObserver(ABC):
    @abstractmethod
    def on_low_stock(self, product_id: str, warehouse_id: str, current_stock: int, threshold: int):
        pass


# Email alert implementation
class EmailAlertObserver(StockAlertObserver):
    def on_low_stock(self, product_id: str, warehouse_id: str, current_stock: int, threshold: int):
        print(f"[EMAIL] Alert: Product {product_id} in warehouse {warehouse_id} "
              f"is low. Stock: {current_stock}, Threshold: {threshold}")


# SMS alert implementation
class SMSAlertObserver(StockAlertObserver):
    def on_low_stock(self, product_id: str, warehouse_id: str, current_stock: int, threshold: int):
        print(f"[SMS] Alert: Product {product_id} stock low in {warehouse_id}")


# ============= STRATEGY PATTERN: Stock Update Strategies =============
# Interface for different stock update strategies
class StockUpdateStrategy(ABC):
    @abstractmethod
    def update_stock(self, current_stock: int, quantity: int) -> bool:
        pass


# Add stock strategy
class AddStockStrategy(StockUpdateStrategy):
    def update_stock(self, current_stock: int, quantity: int) -> bool:
        return quantity > 0  # Simple validation


# Remove stock strategy with validation
class RemoveStockStrategy(StockUpdateStrategy):
    def update_stock(self, current_stock: int, quantity: int) -> bool:
        return current_stock >= quantity and quantity > 0


# ============= CORE DOMAIN MODELS =============
# Product entity - follows Single Responsibility Principle
class Product:
    def __init__(self, product_id: str, name: str, alert_threshold: int):
        self._id = product_id
        self._name = name
        self._alert_threshold = alert_threshold
    
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def alert_threshold(self) -> int:
        return self._alert_threshold


# Warehouse entity
class Warehouse:
    def __init__(self, warehouse_id: str, location: str):
        self._id = warehouse_id
        self._location = location
        # Thread-safe storage for concurrent updates
        self._product_stock: Dict[str, int] = {}
        self._lock = threading.Lock()
    
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def location(self) -> str:
        return self._location
    
    def get_stock(self, product_id: str) -> int:
        with self._lock:
            return self._product_stock.get(product_id, 0)
    
    def set_stock(self, product_id: str, quantity: int):
        with self._lock:
            self._product_stock[product_id] = quantity
    
    def get_all_stock(self) -> Dict[str, int]:
        with self._lock:
            return dict(self._product_stock)


# ============= SINGLETON PATTERN: Inventory Manager =============
# Central inventory management system - Singleton ensures single source of truth
class InventoryManager:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._products: Dict[str, Product] = {}
        self._warehouses: Dict[str, Warehouse] = {}
        self._observers: List[StockAlertObserver] = []
    
    @classmethod
    def get_instance(cls):
        return cls()
    
    # Observer pattern: Register observers
    def add_observer(self, observer: StockAlertObserver):
        self._observers.append(observer)
    
    # Observer pattern: Notify all observers
    def _notify_observers(self, product_id: str, warehouse_id: str, current_stock: int, threshold: int):
        for observer in self._observers:
            observer.on_low_stock(product_id, warehouse_id, current_stock, threshold)
    
    # Add product to system
    def add_product(self, product: Product):
        self._products[product.id] = product
    
    # Add warehouse to system
    def add_warehouse(self, warehouse: Warehouse):
        self._warehouses[warehouse.id] = warehouse
    
    # Strategy Pattern: Update stock with different strategies
    def update_stock(self, product_id: str, warehouse_id: str, quantity: int, 
                     strategy: StockUpdateStrategy) -> bool:
        warehouse = self._warehouses.get(warehouse_id)
        product = self._products.get(product_id)
        
        if warehouse is None or product is None:
            return False
        
        current_stock = warehouse.get_stock(product_id)
        
        # Use strategy to validate update
        if not strategy.update_stock(current_stock, abs(quantity)):
            return False
        
        # Perform the update
        new_stock = current_stock + quantity
        warehouse.set_stock(product_id, new_stock)
        
        # Check threshold and notify observers if low
        if new_stock < product.alert_threshold:
            self._notify_observers(product_id, warehouse_id, new_stock, product.alert_threshold)
        
        return True
    
    # Check if order can be fulfilled
    def check_availability(self, product_id: str, warehouse_id: str, required_quantity: int) -> bool:
        warehouse = self._warehouses.get(warehouse_id)
        if warehouse is None:
            return False
        return warehouse.get_stock(product_id) >= required_quantity
    
    # Query stock by product across all warehouses
    def get_stock_by_product(self, product_id: str) -> Dict[str, int]:
        stock_map = {}
        for warehouse in self._warehouses.values():
            stock = warehouse.get_stock(product_id)
            if stock > 0:
                stock_map[warehouse.id] = stock
        return stock_map
    
    # Query all stock in a warehouse
    def get_stock_by_warehouse(self, warehouse_id: str) -> Dict[str, int]:
        warehouse = self._warehouses.get(warehouse_id)
        return warehouse.get_all_stock() if warehouse else {}
    
    # Future feature: Transfer stock between warehouses
    def transfer_stock(self, product_id: str, from_warehouse_id: str, 
                       to_warehouse_id: str, quantity: int) -> bool:
        # Remove from source using RemoveStrategy
        if not self.update_stock(product_id, from_warehouse_id, -quantity, RemoveStockStrategy()):
            return False
        
        # Add to destination using AddStrategy
        if not self.update_stock(product_id, to_warehouse_id, quantity, AddStockStrategy()):
            # Rollback if destination update fails
            self.update_stock(product_id, from_warehouse_id, quantity, AddStockStrategy())
            return False
        
        return True


# ============= DEMO: Main Function =============
def main():
    # Get Singleton instance
    manager = InventoryManager.get_instance()
    
    # Register observers (Observer Pattern)
    manager.add_observer(EmailAlertObserver())
    manager.add_observer(SMSAlertObserver())
    
    # Create products
    laptop = Product("P001", "Laptop", 10)
    phone = Product("P002", "Phone", 15)
    manager.add_product(laptop)
    manager.add_product(phone)
    
    # Create warehouses
    mumbai = Warehouse("W001", "Mumbai")
    delhi = Warehouse("W002", "Delhi")
    manager.add_warehouse(mumbai)
    manager.add_warehouse(delhi)
    
    # Add stock using Strategy Pattern
    print("=== Adding Initial Stock ===")
    manager.update_stock("P001", "W001", 50, AddStockStrategy())
    manager.update_stock("P002", "W001", 20, AddStockStrategy())
    manager.update_stock("P001", "W002", 30, AddStockStrategy())
    
    # Check availability
    print("\n=== Checking Availability ===")
    print(f"Can fulfill order (P001, W001, 25): "
          f"{manager.check_availability('P001', 'W001', 25)}")
    
    # Remove stock - triggers alert when low
    print("\n=== Removing Stock (Will Trigger Alert) ===")
    manager.update_stock("P001", "W001", -45, RemoveStockStrategy())
    
    # Query stock by product
    print("\n=== Stock by Product P001 ===")
    print(manager.get_stock_by_product("P001"))
    
    # Query stock by warehouse
    print("\n=== Stock in Warehouse W001 ===")
    print(manager.get_stock_by_warehouse("W001"))
    
    # Transfer stock between warehouses
    print("\n=== Transferring Stock ===")
    transferred = manager.transfer_stock("P001", "W002", "W001", 10)
    print(f"Transfer successful: {transferred}")
    print(f"W001 stock after transfer: {manager.get_stock_by_warehouse('W001')}")
    print(f"W002 stock after transfer: {manager.get_stock_by_warehouse('W002')}")


if __name__ == "__main__":
    main()
