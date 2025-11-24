import java.util.*;

// Simple PhoneBook System - Interview LLD Implementation
public class PhoneBookSystem {
    
    // ======= ENTITIES (Single Responsibility Principle) =======
    
    static class Contact {
        String id, name, phoneNumber, email;
        
        public Contact(String id, String name, String phoneNumber, String email) {
            this.id = id; this.name = name; this.phoneNumber = phoneNumber; this.email = email;
        }
        
        public String getName() { return name; }
        public String getPhoneNumber() { return phoneNumber; }
        public String getEmail() { return email; }
        public String getId() { return id; }
        
        @Override
        public String toString() {
            return "Contact{" + name + ", " + phoneNumber + ", " + email + "}";
        }
    }
    
    // ======= FACTORY PATTERN - Contact Creation =======
    
    static class ContactFactory {
        private static int counter = 1000;
        
        public static Contact createContact(String name, String phoneNumber, String email) {
            return new Contact("C" + (++counter), name, phoneNumber, email);
        }
        
        public static Contact createBasicContact(String name, String phoneNumber) {
            return new Contact("C" + (++counter), name, phoneNumber, "N/A");
        }
    }
    
    // ======= STRATEGY PATTERN - Search Strategies =======
    
    interface SearchStrategy {
        List<Contact> search(List<Contact> contacts, String query);
    }
    
    static class NameSearchStrategy implements SearchStrategy {
        public List<Contact> search(List<Contact> contacts, String query) {
            List<Contact> results = new ArrayList<>();
            for (Contact contact : contacts) {
                if (contact.getName().toLowerCase().contains(query.toLowerCase())) {
                    results.add(contact);
                }
            }
            return results;
        }
    }
    
    static class PhoneSearchStrategy implements SearchStrategy {
        public List<Contact> search(List<Contact> contacts, String query) {
            List<Contact> results = new ArrayList<>();
            for (Contact contact : contacts) {
                if (contact.getPhoneNumber().contains(query)) {
                    results.add(contact);
                }
            }
            return results;
        }
    }
    
    static class EmailSearchStrategy implements SearchStrategy {
        public List<Contact> search(List<Contact> contacts, String query) {
            List<Contact> results = new ArrayList<>();
            for (Contact contact : contacts) {
                if (contact.getEmail().toLowerCase().contains(query.toLowerCase())) {
                    results.add(contact);
                }
            }
            return results;
        }
    }
    
    // ======= OBSERVER PATTERN - Notifications =======
    
    interface PhoneBookObserver {
        void notify(String action, Contact contact);
    }
    
    static class LogObserver implements PhoneBookObserver {
        public void notify(String action, Contact contact) {
            System.out.println("📝 Log: " + action + " - " + contact.getName());
        }
    }
    
    static class EmailNotificationObserver implements PhoneBookObserver {
        public void notify(String action, Contact contact) {
            System.out.println("📧 Email: Contact " + contact.getName() + " was " + action);
        }
    }
    
    static class NotificationService {
        private List<PhoneBookObserver> observers = new ArrayList<>();
        
        public void addObserver(PhoneBookObserver observer) {
            observers.add(observer);
        }
        
        public void notifyAll(String action, Contact contact) {
            for (PhoneBookObserver observer : observers) {
                observer.notify(action, contact);
            }
        }
    }
    
    // ======= MAIN PHONEBOOK CLASS - Orchestrates Everything =======
    
    static class PhoneBook {
        private List<Contact> contacts = new ArrayList<>();
        private SearchStrategy searchStrategy = new NameSearchStrategy(); // Default
        private NotificationService notificationService = new NotificationService();
        
        public PhoneBook() {
            // Add default observers
            notificationService.addObserver(new LogObserver());
            notificationService.addObserver(new EmailNotificationObserver());
        }
        
        // Add contact using Factory pattern
        public void addContact(String name, String phoneNumber, String email) {
            Contact contact = ContactFactory.createContact(name, phoneNumber, email);
            contacts.add(contact);
            notificationService.notifyAll("ADDED", contact);
        }
        
        public void addBasicContact(String name, String phoneNumber) {
            Contact contact = ContactFactory.createBasicContact(name, phoneNumber);
            contacts.add(contact);
            notificationService.notifyAll("ADDED", contact);
        }
        
        // Remove contact
        public boolean removeContact(String name) {
            for (int i = 0; i < contacts.size(); i++) {
                Contact contact = contacts.get(i);
                if (contact.getName().equalsIgnoreCase(name)) {
                    contacts.remove(i);
                    notificationService.notifyAll("REMOVED", contact);
                    return true;
                }
            }
            System.out.println("❌ Contact not found: " + name);
            return false;
        }
        
        // Update contact
        public boolean updateContact(String name, String newPhone, String newEmail) {
            for (int i = 0; i < contacts.size(); i++) {
                Contact contact = contacts.get(i);
                if (contact.getName().equalsIgnoreCase(name)) {
                    Contact updatedContact = new Contact(contact.getId(), name, newPhone, newEmail);
                    contacts.set(i, updatedContact);
                    notificationService.notifyAll("UPDATED", updatedContact);
                    return true;
                }
            }
            System.out.println("❌ Contact not found: " + name);
            return false;
        }
        
        // Search using Strategy pattern
        public void searchContacts(String query) {
            List<Contact> results = searchStrategy.search(contacts, query);
            if (results.isEmpty()) {
                System.out.println("❌ No contacts found for: " + query);
            } else {
                System.out.println("🔍 Search Results for '" + query + "':");
                for (Contact contact : results) {
                    System.out.println("  " + contact);
                }
            }
        }
        
        // Change search strategy - Strategy Pattern
        public void setSearchStrategy(SearchStrategy strategy) {
            this.searchStrategy = strategy;
        }
        
        // Display all contacts
        public void displayAllContacts() {
            System.out.println("\n📞 All Contacts (" + contacts.size() + "):");
            if (contacts.isEmpty()) {
                System.out.println("  No contacts available");
            } else {
                for (Contact contact : contacts) {
                    System.out.println("  " + contact);
                }
            }
        }
        
        // Get contacts count
        public int getContactsCount() {
            return contacts.size();
        }
    }
    
    // ======= DEMO - Shows All Patterns In Action =======
    
    public static void main(String[] args) {
        System.out.println("📱 PhoneBook System Demo - Design Patterns Showcase");
        System.out.println("=" .repeat(55));
        
        PhoneBook phoneBook = new PhoneBook();
        
        // Test Factory Pattern - Creating contacts
        System.out.println("\n➕ Adding Contacts (Factory Pattern):");
        phoneBook.addContact("John Doe", "123-456-7890", "john@email.com");
        phoneBook.addContact("Jane Smith", "987-654-3210", "jane@email.com");
        phoneBook.addBasicContact("Bob Wilson", "555-123-4567"); // Factory creates with N/A email
        
        // Display all contacts
        phoneBook.displayAllContacts();
        
        // Test Strategy Pattern - Different search strategies
        System.out.println("\n🔍 Testing Search Strategies:");
        
        // Search by name (default strategy)
        phoneBook.searchContacts("John");
        
        // Switch to phone search strategy
        System.out.println("\n📞 Switching to Phone Search Strategy:");
        phoneBook.setSearchStrategy(new PhoneSearchStrategy());
        phoneBook.searchContacts("555");
        
        // Switch to email search strategy
        System.out.println("\n📧 Switching to Email Search Strategy:");
        phoneBook.setSearchStrategy(new EmailSearchStrategy());
        phoneBook.searchContacts("jane");
        
        // Test Observer Pattern - Update and remove operations
        System.out.println("\n✏️ Testing Update Operation (Observer Pattern):");
        phoneBook.updateContact("John Doe", "111-222-3333", "john.doe@newmail.com");
        
        System.out.println("\n🗑️ Testing Remove Operation (Observer Pattern):");
        phoneBook.removeContact("Bob Wilson");
        
        // Final display
        phoneBook.displayAllContacts();
        
        System.out.println("\n✅ Demo completed successfully!");
        System.out.println("Total contacts: " + phoneBook.getContactsCount());
    }
}

/* 
🎯 DESIGN PATTERNS USED:
1. Factory Pattern - ContactFactory creates different types of contacts
2. Strategy Pattern - Different search strategies (Name, Phone, Email)  
3. Observer Pattern - NotificationService for add/update/remove events
4. SOLID Principles - Each class has single responsibility

📝 INTERVIEW EXPLANATION:
"This phonebook uses Factory to create contacts, Strategy for flexible search, 
Observer for notifications, and follows SOLID principles with focused classes."
*/
