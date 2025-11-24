# basic program for me to solve for interview

## Array operations
def find_max(arr):
    if not arr:
        return None
    max_val = arr[0]
    for num in arr:
        if num > max_val:
            max_val = num
    return max_val

def reverse_array(arr):
    left, right = 0, len(arr) - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1
    return arr

# String operations
def is_palindrome(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]

def count_vowels(s):
    vowels = "aeiou"
    count = 0
    for char in s.lower():
        if char in vowels:
            count += 1
    return count

# Mathematical operations
def is_prime(n):
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True

def fibonacci(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# Search and sort
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

# Data structures
class Stack:
    def __init__(self):
        self.items = []
    
    def push(self, item):
        self.items.append(item)
    
    def pop(self):
        return self.items.pop() if self.items else None
    
    def is_empty(self):
        return len(self.items) == 0

def main():
    print("=== Basic Python Interview Practice Program ===\n")
    
    # Array operations
    numbers = [5, 2, 8, 1, 9, 3]
    print(f"Original array: {numbers}")
    print(f"Maximum element: {find_max(numbers)}")
    print(f"Reversed array: {reverse_array(numbers.copy())}")
    print(f"Sorted array: {bubble_sort(numbers.copy())}")
    
    # String operations
    test_string = "A man a plan a canal Panama"
    print(f"\nString: '{test_string}'")
    print(f"Is palindrome: {is_palindrome(test_string)}")
    print(f"Vowel count: {count_vowels(test_string)}")
    
    # Mathematical operations
    test_num = 17
    print(f"\nNumber: {test_num}")
    print(f"Is prime: {is_prime(test_num)}")
    print(f"Fibonacci sequence up to 10: {[fibonacci(i) for i in range(10)]}")
    
    # Search operations
    sorted_arr = [1, 3, 5, 7, 9, 11, 13]
    target = 7
    print(f"\nSearching for {target} in {sorted_arr}")
    print(f"Binary search result: index {binary_search(sorted_arr, target)}")
    
    # Stack operations
    stack = Stack()
    stack.push(10)
    stack.push(20)
    stack.push(30)
    print(f"\nStack operations:")
    print(f"Popped: {stack.pop()}")
    print(f"Is empty: {stack.is_empty()}")

if __name__ == "__main__":
    main()