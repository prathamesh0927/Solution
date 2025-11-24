// Create a stack data structure from scratch (without using collection
// classes). Implement push, pop — unlimited size.

public class Program {
    public static void main(String[] args) {
        Stack stack = new Stack();
        
        System.out.println("=== Stack Implementation (Linked List - Truly Unlimited) ===\n");
        
        // Test 1: Basic push operations
        System.out.println("1. Pushing elements: 10, 20, 30, 40, 50");
        stack.push(10);
        stack.push(20);
        stack.push(30);
        stack.push(40);
        stack.push(50);
        System.out.println("   Size: " + stack.size() + ", Top: " + stack.peek());
        
        // Test 2: Pop operations
        System.out.println("\n2. Pop operations:");
        System.out.println("   Popped: " + stack.pop() + " (Size: " + stack.size() + ")");
        System.out.println("   Popped: " + stack.pop() + " (Size: " + stack.size() + ")");
        System.out.println("   Current top: " + stack.peek());
        
        // Test 3: Unlimited size - no resizing needed!
        System.out.println("\n3. Testing unlimited size (no resizing overhead):");
        for (int i = 1; i <= 10000; i++) {
            stack.push(i);
        }
        System.out.println("   Pushed 10,000 more elements. Size: " + stack.size());
        System.out.println("   Top: " + stack.peek());
        
        // Test 4: Pop all elements
        System.out.println("\n4. Popping all elements:");
        int count = 0;
        while (!stack.isEmpty()) {
            stack.pop();
            count++;
        }
        System.out.println("   Popped " + count + " elements");
        System.out.println("   Is empty: " + stack.isEmpty());
        
        // Test 5: Error handling
        System.out.println("\n5. Error handling:");
        try {
            stack.pop();
        } catch (RuntimeException e) {
            System.out.println("   ✓ Pop on empty: " + e.getMessage());
        }
        
        try {
            stack.peek();
        } catch (RuntimeException e) {
            System.out.println("   ✓ Peek on empty: " + e.getMessage());
        }
        
        System.out.println("\n=== All tests passed! ===");
    }
}

/**
 * Stack implementation using Linked List (Node-based)
 * 
 * ADVANTAGES for UNLIMITED SIZE:
 *   - No resizing needed (truly unlimited)
 *   - No array copying overhead
 *   - Consistent O(1) performance
 * 
 * Time Complexity:
 *   - push: O(1) - always constant time
 *   - pop: O(1) - always constant time
 *   - peek: O(1)
 *   - isEmpty: O(1)
 *   - size: O(1)
 * 
 * Space Complexity: O(n) where n is number of elements
 */
class Stack {
    // Inner class for Node
    private class Node {
        int data;
        Node next;
        
        Node(int data) {
            this.data = data;
            this.next = null;
        }
    }
    
    private Node top;  // Points to top element
    private int size;  // Track size for O(1) size operation
    
    /**
     * Initialize empty stack
     */
    public Stack() {
        top = null;
        size = 0;
    }
    
    /**
     * Push element onto stack - O(1)
     * No resizing needed - truly unlimited!
     * @param value the element to push
     */
    public void push(int value) {
        Node newNode = new Node(value);
        newNode.next = top;
        top = newNode;
        size++;
    }
    
    /**
     * Remove and return top element - O(1)
     * @return the top element
     * @throws RuntimeException if stack is empty
     */
    public int pop() {
        if (isEmpty()) {
            throw new RuntimeException("Stack Underflow: Cannot pop from empty stack");
        }
        int value = top.data;
        top = top.next;
        size--;
        return value;
    }
    
    /**
     * Return top element without removing - O(1)
     * @return the top element
     * @throws RuntimeException if stack is empty
     */
    public int peek() {
        if (isEmpty()) {
            throw new RuntimeException("Stack is empty: Cannot peek");
        }
        return top.data;
    }
    
    /**
     * Check if stack is empty - O(1)
     * @return true if empty, false otherwise
     */
    public boolean isEmpty() {
        return top == null;
    }
    
    /**
     * Get number of elements - O(1)
     * @return current size of stack
     */
    public int size() {
        return size;
    }
}