from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Dict
import threading


# STRATEGY PATTERN: Different payment strategies
class PaymentStrategy(ABC):
    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        pass


class CreditCardPayment(PaymentStrategy):
    def process_payment(self, amount: float) -> bool:
        return amount > 0


class UPIPayment(PaymentStrategy):
    def process_payment(self, amount: float) -> bool:
        return amount > 0 and amount < 100000


# Order Status Enum
class OrderStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"
    REFUNDED = "REFUNDED"


# OBSERVER PATTERN: Order status notifications
class OrderObserver(ABC):
    @abstractmethod
    def on_order_status_change(self, order: 'Order', status: OrderStatus):
        pass


class InventoryObserver(OrderObserver):
    def on_order_status_change(self, order: 'Order', status: OrderStatus):
        if status == OrderStatus.CONFIRMED:
            print(f"Inventory updated for order: {order.order_id}")


class NotificationObserver(OrderObserver):
    def on_order_status_change(self, order: 'Order', status: OrderStatus):
        print(f"Notification sent: Order {order.order_id} is {status.value}")


# Domain Models
class OrderItem:
    def __init__(self, item_id: str, quantity: int, price_per_unit: float):
        self.item_id = item_id
        self.quantity = quantity
        self.price_per_unit = price_per_unit
    
    def get_total(self) -> float:
        return self.quantity * self.price_per_unit


class Order:
    def __init__(self, order_id: str):
        self.order_id = order_id
        self.items: List[OrderItem] = []
        self.status = OrderStatus.PENDING
        self.total_amount = 0.0
        self.gst_amount = 0.0
    
    # GST-compliant pricing (18% GST)
    def calculate_total(self):
        base_amount = sum(item.get_total() for item in self.items)
        self.gst_amount = base_amount * 0.18
        self.total_amount = base_amount + self.gst_amount
    
    def add_item(self, item: OrderItem):
        self.items.append(item)
    
    def remove_item(self, item: OrderItem):
        self.items.remove(item)


# SINGLETON PATTERN: Inventory Management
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
        self.stock: Dict[str, int] = {
            "ITEM001": 100,
            "ITEM002": 50,
            "ITEM003": 200
        }
        self._stock_lock = threading.Lock()
    
    @classmethod
    def get_instance(cls):
        return cls()
    
    # Thread-safe inventory check and reserve
    def check_and_reserve(self, items: List[OrderItem]) -> bool:
        with self._stock_lock:
            # Check availability first
            for item in items:
                if item.item_id not in self.stock or self.stock[item.item_id] < item.quantity:
                    return False
            
            # Reserve items
            for item in items:
                self.stock[item.item_id] -= item.quantity
            
            return True
    
    def release_items(self, items: List[OrderItem]):
        with self._stock_lock:
            for item in items:
                self.stock[item.item_id] = self.stock.get(item.item_id, 0) + item.quantity


# FACTORY PATTERN: Order creation
class OrderFactory:
    _order_counter = 1000
    _lock = threading.Lock()
    
    @classmethod
    def create_order(cls, items: List[OrderItem]) -> Order:
        with cls._lock:
            cls._order_counter += 1
            order = Order(f"ORD{cls._order_counter}")
        
        for item in items:
            order.add_item(item)
        order.calculate_total()
        return order


# Main Service Class (Follows Single Responsibility Principle)
class OrderProcessingService:
    def __init__(self):
        self.observers: List[OrderObserver] = []
        self.inventory = InventoryManager.get_instance()
        self.orders: Dict[str, Order] = {}
        self._lock = threading.Lock()
    
    def register_observer(self, observer: OrderObserver):
        self.observers.append(observer)
    
    def _notify_observers(self, order: Order, new_status: OrderStatus):
        for observer in self.observers:
            observer.on_order_status_change(order, new_status)
    
    # Main order processing flow with validation
    def process_order(self, items: List[OrderItem], payment_strategy: PaymentStrategy) -> str:
        with self._lock:
            # Step 1: Create order using Factory
            order = OrderFactory.create_order(items)
            self.orders[order.order_id] = order
            
            # Step 2: Validate inventory availability
            if not self.inventory.check_and_reserve(order.items):
                order.status = OrderStatus.CANCELLED
                self._notify_observers(order, OrderStatus.CANCELLED)
                return "Order failed: Items not available"
            
            # Step 3: Process payment using Strategy Pattern
            payment_success = payment_strategy.process_payment(order.total_amount)
            
            if payment_success:
                order.status = OrderStatus.CONFIRMED
                self._notify_observers(order, OrderStatus.CONFIRMED)
                return (f"Order confirmed: {order.order_id} | Total: ₹{order.total_amount:.2f} "
                       f"(incl. GST: ₹{order.gst_amount:.2f})")
            else:
                # Payment failed - release inventory
                self.inventory.release_items(order.items)
                order.status = OrderStatus.CANCELLED
                self._notify_observers(order, OrderStatus.CANCELLED)
                return "Order failed: Payment declined"
    
    # Ship order
    def ship_order(self, order_id: str):
        order = self.orders.get(order_id)
        if order and order.status == OrderStatus.CONFIRMED:
            order.status = OrderStatus.SHIPPED
            self._notify_observers(order, OrderStatus.SHIPPED)
    
    # Refund support (extensibility requirement)
    def refund_order(self, order_id: str):
        order = self.orders.get(order_id)
        if order and order.status != OrderStatus.REFUNDED:
            self.inventory.release_items(order.items)
            order.status = OrderStatus.REFUNDED
            self._notify_observers(order, OrderStatus.REFUNDED)
    
    def get_order(self, order_id: str) -> Order:
        return self.orders.get(order_id)


# Demo
def main():
    print("=== Order Processing System Demo ===\n")
    
    # Setup service with observers
    service = OrderProcessingService()
    service.register_observer(InventoryObserver())
    service.register_observer(NotificationObserver())
    
    # Test Case 1: Successful order with Credit Card
    print("Test 1: Successful Order")
    items1 = [
        OrderItem("ITEM001", 2, 500.0),
        OrderItem("ITEM002", 1, 1200.0)
    ]
    result1 = service.process_order(items1, CreditCardPayment())
    print(result1 + "\n")
    
    # Test Case 2: Failed order - UPI limit exceeded
    print("Test 2: Payment Failure")
    items2 = [OrderItem("ITEM003", 1000, 150.0)]
    result2 = service.process_order(items2, UPIPayment())
    print(result2 + "\n")
    
    # Test Case 3: Ship order
    print("Test 3: Ship Order")
    service.ship_order("ORD1001")
    print("Order shipped\n")
    
    # Test Case 4: Refund
    print("Test 4: Refund Order")
    service.refund_order("ORD1001")
    print("Order refunded")
    
    print("\n=== Design Patterns Used ===")
    print("1. Strategy Pattern: PaymentStrategy for different payment methods")
    print("2. Observer Pattern: Order status change notifications")
    print("3. Singleton Pattern: InventoryManager for thread-safe inventory")
    print("4. Factory Pattern: OrderFactory for order creation")
    print("\n=== SOLID Principles ===")
    print("- Single Responsibility: Each class has one purpose")
    print("- Open/Closed: Extensible via strategies and observers")
    print("- Liskov Substitution: All payment strategies are interchangeable")
    print("- Interface Segregation: Focused interfaces")
    print("- Dependency Inversion: Service depends on abstractions")


if __name__ == "__main__":
    main()
