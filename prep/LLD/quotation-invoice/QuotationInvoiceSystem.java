import java.util.*;

// STRATEGY PATTERN - Tax calculation strategies (Open/Closed Principle)
interface TaxStrategy {
    double calculateTax(double amount);
}

class GSTTaxStrategy implements TaxStrategy {
    public double calculateTax(double amount) { return amount * 0.18; }
}

class CustomTaxStrategy implements TaxStrategy {
    private double rate;
    public CustomTaxStrategy(double rate) { this.rate = rate; }
    public double calculateTax(double amount) { return amount * rate; }
}

// Item entity
class LineItem {
    String name;
    int quantity;
    double price;
    
    public LineItem(String name, int quantity, double price) {
        this.name = name; this.quantity = quantity; this.price = price;
    }
    
    public double getTotal() { return quantity * price; }
}

// STATE PATTERN - Quotation states
interface QuotationState {
    void approve(Quotation q);
    void reject(Quotation q);
    Invoice convertToInvoice(Quotation q);
    String getStateName();
}

class DraftState implements QuotationState {
    public void approve(Quotation q) { q.setState(new ApprovedState()); }
    public void reject(Quotation q) { q.setState(new RejectedState()); }
    public Invoice convertToInvoice(Quotation q) { 
        throw new IllegalStateException("Cannot convert DRAFT to invoice");
    }
    public String getStateName() { return "DRAFT"; }
}

class ApprovedState implements QuotationState {
    public void approve(Quotation q) { 
        throw new IllegalStateException("Already approved");
    }
    public void reject(Quotation q) { 
        throw new IllegalStateException("Cannot reject approved quotation");
    }
    public Invoice convertToInvoice(Quotation q) { 
        q.setState(new InvoicedState());
        return InvoiceFactory.createFromQuotation(q); // FACTORY PATTERN
    }
    public String getStateName() { return "APPROVED"; }
}

class RejectedState implements QuotationState {
    public void approve(Quotation q) { 
        throw new IllegalStateException("Cannot approve rejected quotation");
    }
    public void reject(Quotation q) { 
        throw new IllegalStateException("Already rejected");
    }
    public Invoice convertToInvoice(Quotation q) { 
        throw new IllegalStateException("Cannot convert REJECTED to invoice");
    }
    public String getStateName() { return "REJECTED"; }
}

class InvoicedState implements QuotationState {
    public void approve(Quotation q) { 
        throw new IllegalStateException("Already invoiced");
    }
    public void reject(Quotation q) { 
        throw new IllegalStateException("Cannot reject invoiced quotation");
    }
    public Invoice convertToInvoice(Quotation q) { 
        throw new IllegalStateException("Already converted to invoice");
    }
    public String getStateName() { return "INVOICED"; }
}

// Quotation entity - Context for State Pattern
class Quotation {
    String id;
    String customerId;
    List<LineItem> items;
    QuotationState state;
    TaxStrategy taxStrategy;
    
    public Quotation(String id, String customerId, TaxStrategy taxStrategy) {
        this.id = id; this.customerId = customerId;
        this.items = new ArrayList<>();
        this.state = new DraftState(); // Initial state
        this.taxStrategy = taxStrategy;
    }
    
    public void addItem(LineItem item) { items.add(item); }
    
    public void setState(QuotationState state) { this.state = state; }
    
    public void approve() { state.approve(this); }
    public void reject() { state.reject(this); }
    public Invoice convertToInvoice() { return state.convertToInvoice(this); }
    
    public double getSubtotal() {
        return items.stream().mapToDouble(LineItem::getTotal).sum();
    }
    
    public double getTax() {
        return taxStrategy.calculateTax(getSubtotal()); // STRATEGY PATTERN
    }
    
    public double getTotal() { return getSubtotal() + getTax(); }
    
    public String getStateInfo() { return state.getStateName(); }
}

// Invoice entity
class Invoice {
    String id;
    String quotationId;
    String customerId;
    List<LineItem> items;
    double subtotal;
    double tax;
    double total;
    Date issuedDate;
    
    public Invoice(String id, Quotation quotation) {
        this.id = id;
        this.quotationId = quotation.id;
        this.customerId = quotation.customerId;
        this.items = new ArrayList<>(quotation.items);
        this.subtotal = quotation.getSubtotal();
        this.tax = quotation.getTax();
        this.total = quotation.getTotal();
        this.issuedDate = new Date();
    }
}

// FACTORY PATTERN - Create invoices from quotations
class InvoiceFactory {
    private static int invoiceCounter = 1000;
    
    public static Invoice createFromQuotation(Quotation quotation) {
        return new Invoice("INV-" + (++invoiceCounter), quotation);
    }
}

// Inventory Service - Validates item availability (Single Responsibility)
class InventoryService {
    private Map<String, Integer> stock = new HashMap<>();
    
    public InventoryService() {
        stock.put("Widget A", 100);
        stock.put("Widget B", 50);
        stock.put("Bolt", 500);
    }
    
    public boolean isAvailable(String itemName, int quantity) {
        return stock.getOrDefault(itemName, 0) >= quantity;
    }
    
    public boolean validateItems(List<LineItem> items) {
        return items.stream().allMatch(i -> isAvailable(i.name, i.quantity));
    }
}

// Main Service - Orchestrates the system (Dependency Inversion)
class QuotationInvoiceService {
    private InventoryService inventoryService;
    private Map<String, Quotation> quotations = new HashMap<>();
    private Map<String, Invoice> invoices = new HashMap<>();
    private int quotationCounter = 1;
    
    public QuotationInvoiceService(InventoryService inventoryService) {
        this.inventoryService = inventoryService; // Dependency Injection
    }
    
    public Quotation createQuotation(String customerId, List<LineItem> items, TaxStrategy taxStrategy) {
        if (!inventoryService.validateItems(items)) {
            throw new IllegalStateException("Items not available in inventory");
        }
        
        Quotation quotation = new Quotation("QT-" + (quotationCounter++), customerId, taxStrategy);
        items.forEach(quotation::addItem);
        quotations.put(quotation.id, quotation);
        return quotation;
    }
    
    public Invoice processQuotation(String quotationId) {
        Quotation q = quotations.get(quotationId);
        if (q == null) throw new IllegalArgumentException("Quotation not found");
        
        Invoice invoice = q.convertToInvoice();
        invoices.put(invoice.id, invoice);
        return invoice;
    }
}

// Demo
public class QuotationInvoiceSystem {
    public static void main(String[] args) {
        InventoryService inventory = new InventoryService();
        QuotationInvoiceService service = new QuotationInvoiceService(inventory);
        
        // Create quotation with GST
        List<LineItem> items = Arrays.asList(
            new LineItem("Widget A", 10, 100.0),
            new LineItem("Bolt", 50, 2.0)
        );
        
        Quotation q1 = service.createQuotation("CUST-001", items, new GSTTaxStrategy());
        System.out.println("Quotation " + q1.id + " created - State: " + q1.getStateInfo());
        System.out.println("Subtotal: " + q1.getSubtotal() + ", Tax: " + q1.getTax() + ", Total: " + q1.getTotal());
        
        // Approve and convert to invoice
        q1.approve();
        System.out.println("State after approval: " + q1.getStateInfo());
        
        Invoice inv = service.processQuotation(q1.id);
        System.out.println("Invoice " + inv.id + " created from " + inv.quotationId);
        System.out.println("Final State: " + q1.getStateInfo());
        
        // Test state transitions
        try {
            q1.approve(); // Should throw exception
        } catch (IllegalStateException e) {
            System.out.println("Expected error: " + e.getMessage());
        }
        
        // Custom tax rate example
        Quotation q2 = service.createQuotation("CUST-002", 
            Arrays.asList(new LineItem("Widget B", 5, 200.0)), 
            new CustomTaxStrategy(0.15));
        System.out.println("\nQuotation with custom tax: " + q2.getTax());
    }
}
