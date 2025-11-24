from abc import ABC, abstractmethod
from typing import List, Dict
from datetime import datetime


# STRATEGY PATTERN - Tax calculation strategies (Open/Closed Principle)
class TaxStrategy(ABC):
    @abstractmethod
    def calculate_tax(self, amount: float) -> float:
        pass


class GSTTaxStrategy(TaxStrategy):
    def calculate_tax(self, amount: float) -> float:
        return amount * 0.18


class CustomTaxStrategy(TaxStrategy):
    def __init__(self, rate: float):
        self.rate = rate
    
    def calculate_tax(self, amount: float) -> float:
        return amount * self.rate


# Item entity
class LineItem:
    def __init__(self, name: str, quantity: int, price: float):
        self.name = name
        self.quantity = quantity
        self.price = price
    
    def get_total(self) -> float:
        return self.quantity * self.price


# Forward declaration for type hints
class Quotation:
    pass


class Invoice:
    pass


# STATE PATTERN - Quotation states
class QuotationState(ABC):
    @abstractmethod
    def approve(self, quotation: Quotation):
        pass
    
    @abstractmethod
    def reject(self, quotation: Quotation):
        pass
    
    @abstractmethod
    def convert_to_invoice(self, quotation: Quotation) -> Invoice:
        pass
    
    @abstractmethod
    def get_state_name(self) -> str:
        pass


class DraftState(QuotationState):
    def approve(self, quotation: Quotation):
        quotation.set_state(ApprovedState())
    
    def reject(self, quotation: Quotation):
        quotation.set_state(RejectedState())
    
    def convert_to_invoice(self, quotation: Quotation) -> Invoice:
        raise ValueError("Cannot convert DRAFT to invoice")
    
    def get_state_name(self) -> str:
        return "DRAFT"


class ApprovedState(QuotationState):
    def approve(self, quotation: Quotation):
        raise ValueError("Already approved")
    
    def reject(self, quotation: Quotation):
        raise ValueError("Cannot reject approved quotation")
    
    def convert_to_invoice(self, quotation: Quotation) -> Invoice:
        quotation.set_state(InvoicedState())
        return InvoiceFactory.create_from_quotation(quotation)  # FACTORY PATTERN
    
    def get_state_name(self) -> str:
        return "APPROVED"


class RejectedState(QuotationState):
    def approve(self, quotation: Quotation):
        raise ValueError("Cannot approve rejected quotation")
    
    def reject(self, quotation: Quotation):
        raise ValueError("Already rejected")
    
    def convert_to_invoice(self, quotation: Quotation) -> Invoice:
        raise ValueError("Cannot convert REJECTED to invoice")
    
    def get_state_name(self) -> str:
        return "REJECTED"


class InvoicedState(QuotationState):
    def approve(self, quotation: Quotation):
        raise ValueError("Already invoiced")
    
    def reject(self, quotation: Quotation):
        raise ValueError("Cannot reject invoiced quotation")
    
    def convert_to_invoice(self, quotation: Quotation) -> Invoice:
        raise ValueError("Already converted to invoice")
    
    def get_state_name(self) -> str:
        return "INVOICED"


# Quotation entity - Context for State Pattern
class Quotation:
    def __init__(self, quotation_id: str, customer_id: str, tax_strategy: TaxStrategy):
        self.id = quotation_id
        self.customer_id = customer_id
        self.items: List[LineItem] = []
        self.state: QuotationState = DraftState()  # Initial state
        self.tax_strategy = tax_strategy
    
    def add_item(self, item: LineItem):
        self.items.append(item)
    
    def set_state(self, state: QuotationState):
        self.state = state
    
    def approve(self):
        self.state.approve(self)
    
    def reject(self):
        self.state.reject(self)
    
    def convert_to_invoice(self) -> Invoice:
        return self.state.convert_to_invoice(self)
    
    def get_subtotal(self) -> float:
        return sum(item.get_total() for item in self.items)
    
    def get_tax(self) -> float:
        return self.tax_strategy.calculate_tax(self.get_subtotal())  # STRATEGY PATTERN
    
    def get_total(self) -> float:
        return self.get_subtotal() + self.get_tax()
    
    def get_state_info(self) -> str:
        return self.state.get_state_name()


# Invoice entity
class Invoice:
    def __init__(self, invoice_id: str, quotation: Quotation):
        self.id = invoice_id
        self.quotation_id = quotation.id
        self.customer_id = quotation.customer_id
        self.items = list(quotation.items)  # Copy items
        self.subtotal = quotation.get_subtotal()
        self.tax = quotation.get_tax()
        self.total = quotation.get_total()
        self.issued_date = datetime.now()


# FACTORY PATTERN - Create invoices from quotations
class InvoiceFactory:
    _invoice_counter = 1000
    
    @classmethod
    def create_from_quotation(cls, quotation: Quotation) -> Invoice:
        cls._invoice_counter += 1
        return Invoice(f"INV-{cls._invoice_counter}", quotation)


# Inventory Service - Validates item availability (Single Responsibility)
class InventoryService:
    def __init__(self):
        self.stock: Dict[str, int] = {
            "Widget A": 100,
            "Widget B": 50,
            "Bolt": 500
        }
    
    def is_available(self, item_name: str, quantity: int) -> bool:
        return self.stock.get(item_name, 0) >= quantity
    
    def validate_items(self, items: List[LineItem]) -> bool:
        return all(self.is_available(item.name, item.quantity) for item in items)


# Main Service - Orchestrates the system (Dependency Inversion)
class QuotationInvoiceService:
    def __init__(self, inventory_service: InventoryService):
        self.inventory_service = inventory_service  # Dependency Injection
        self.quotations: Dict[str, Quotation] = {}
        self.invoices: Dict[str, Invoice] = {}
        self.quotation_counter = 1
    
    def create_quotation(self, customer_id: str, items: List[LineItem], 
                        tax_strategy: TaxStrategy) -> Quotation:
        if not self.inventory_service.validate_items(items):
            raise ValueError("Items not available in inventory")
        
        quotation = Quotation(f"QT-{self.quotation_counter}", customer_id, tax_strategy)
        self.quotation_counter += 1
        
        for item in items:
            quotation.add_item(item)
        
        self.quotations[quotation.id] = quotation
        return quotation
    
    def process_quotation(self, quotation_id: str) -> Invoice:
        quotation = self.quotations.get(quotation_id)
        if quotation is None:
            raise ValueError("Quotation not found")
        
        invoice = quotation.convert_to_invoice()
        self.invoices[invoice.id] = invoice
        return invoice


# Demo
def main():
    inventory = InventoryService()
    service = QuotationInvoiceService(inventory)
    
    # Create quotation with GST
    items = [
        LineItem("Widget A", 10, 100.0),
        LineItem("Bolt", 50, 2.0)
    ]
    
    q1 = service.create_quotation("CUST-001", items, GSTTaxStrategy())
    print(f"Quotation {q1.id} created - State: {q1.get_state_info()}")
    print(f"Subtotal: {q1.get_subtotal()}, Tax: {q1.get_tax()}, Total: {q1.get_total()}")
    
    # Approve and convert to invoice
    q1.approve()
    print(f"State after approval: {q1.get_state_info()}")
    
    inv = service.process_quotation(q1.id)
    print(f"Invoice {inv.id} created from {inv.quotation_id}")
    print(f"Final State: {q1.get_state_info()}")
    
    # Test state transitions
    try:
        q1.approve()  # Should throw exception
    except ValueError as e:
        print(f"Expected error: {e}")
    
    # Custom tax rate example
    q2 = service.create_quotation("CUST-002",
                                  [LineItem("Widget B", 5, 200.0)],
                                  CustomTaxStrategy(0.15))
    print(f"\nQuotation with custom tax: {q2.get_tax()}")


if __name__ == "__main__":
    main()
