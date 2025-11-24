Create a stack data structure from scratch (without using collection classes). Implement push, pop — unlimited size.

<details>
<summary>Click to expand answer</summary>

```java
// SimpleStack.java
public class SimpleStack<T> {
    private static class Node<E> {
        E value;
        Node<E> next;
        Node(E value, Node<E> next) { this.value = value; this.next = next; }
    }

    private Node<T> top;
    private int size;

    // Push: O(1)
    public void push(T value) {
        top = new Node<>(value, top);
        size++;
    }

    // Pop: O(1). Throws exception if empty.
    public T pop() {
        if (isEmpty()) throw new IllegalStateException("pop from empty stack");
        T val = top.value;
        top = top.next;
        size--;
        return val;
    }

    // Peek: O(1). Throws exception if empty.
    public T peek() {
        if (isEmpty()) throw new IllegalStateException("peek from empty stack");
        return top.value;
    }

    public boolean isEmpty() {
        return top == null;
    }

    public int size() {
        return size;
    }

    // Clear the stack: O(n)
    public void clear() {
        top = null;
        size = 0;
    }

    // Example usage
    public static void main(String[] args) {
        SimpleStack<Integer> s = new SimpleStack<>();
        s.push(10);
        s.push(20);
        System.out.println(s.pop()); // 20
        System.out.println(s.peek()); // 10
        System.out.println(s.size()); // 1
    }
}
```

</details>

Given a matrix (rows, cols), print the elements in zig-zag order.” (matrix zigzag traversal)

<details>
<summary>Click to expand answer</summary>

```java
public class MatrixZigZag {
    public static void printZigZag(int[][] matrix) {
        int rows = matrix.length;
        int cols = matrix[0].length;

        for (int i = 0; i < rows; i++) {
            if (i % 2 == 0) { // Even rows: left to right
                for (int j = 0; j < cols; j++) {
                    System.out.print(matrix[i][j] + " ");
                }
            } else { // Odd rows: right to left
                for (int j = cols - 1; j >= 0; j--) {
                    System.out.print(matrix[i][j] + " ");
                }
            }
        }
    }

    public static void main(String[] args) {
        int[][] matrix = {
            {1, 2, 3},
            {4, 5, 6},
            {7, 8, 9}
        };

        printZigZag(matrix);
    }
}
```

</details>

Given a matrix (rows, cols), print the elements in diagonal zig-zag order. (matrix diagonal zigzag traversal)

<details>
<summary>Click to expand answer</summary>

```java
public class MatrixDiagonalZigZag {

    public static void printDiagonalZigZag(int[][] matrix) {
        if (matrix == null || matrix.length == 0) return;

        int m = matrix.length, n = matrix[0].length;
        int[] result = new int[m * n];
        int idx = 0;

        // Traverse all diagonals
        for (int sum = 0; sum < m + n - 1; sum++) {
            if (sum % 2 == 0) { // Even diagonals: go up
                int row = sum < m ? sum : m - 1;
                int col = sum < m ? 0 : sum - m + 1;
                while (row >= 0 && col < n) {
                    result[idx++] = matrix[row--][col++];
                }
            } else { // Odd diagonals: go down
                int col = sum < n ? sum : n - 1;
                int row = sum < n ? 0 : sum - n + 1;
                while (col >= 0 && row < m) {
                    result[idx++] = matrix[row++][col--];
                }
            }
        }

        for (int num : result) System.out.print(num + " ");
    }

    public static void main(String[] args) {
        int[][] matrix = {{1,2,3},{4,5,6},{7,8,9}};
        printDiagonalZigZag(matrix); // Output: 1 2 4 7 5 3 6 8 9
    }
}
```

</details>

1. Monthly average (or monthly aggregation)

Problem: Given a reviews table with columns (product_id, stars, submit_date), compute the average stars per month per product.

<details>
<summary>Click to expand answer</summary>

```SQL
SELECT product_id, DATE_FORMAT(submit_date, '%Y-%m') AS month, AVG(stars) AS avg_stars
FROM reviews
GROUP BY product_id, month;


SELECT
  product_id,
  DATE_TRUNC('month', submit_date) AS month,
  AVG(stars) AS avg_stars
FROM reviews
GROUP BY product_id, month
ORDER BY product_id, month;

```

</details>

2. Join + Aggregation: count domains per customer in a year

Problem: You have two tables:

customers(id, name, ...)

domains(customer_id, domain_name, created_date)
Find how many domains each customer registered in year 2021.

<details>
<summary>Click to expand answer</summary>

```SQL
SELECT
  c.id,
  c.name,
  COUNT(d.domain_name) AS domain_count
FROM customers c
LEFT JOIN domains d ON c.id = d.customer_id
WHERE YEAR(d.created_date) = 2021
GROUP BY c.id, c.name;

SELECT
  c.id AS customer_id,
  c.name,
  COUNT(d.domain_name) AS num_domains_2021
FROM customers c
LEFT JOIN domains d
  ON d.customer_id = c.id
     WHERE d.created_date BETWEEN '2021-01-01' AND '2021-12-31'
GROUP BY c.id, c.name
ORDER BY num_domains_2021 DESC;

```

</details>

Find duplicates

Problem: Given a users table with possible duplicate email addresses, find all emails that appear more than once.

<details>
<summary>Click to expand answer</summary>

```SQL
SELECT email, COUNT(*) AS count
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

SELECT u.*
FROM users u
JOIN (
  SELECT email
  FROM users
  GROUP BY email
  HAVING COUNT(*) > 1
) dup ON u.email = dup.email
ORDER BY u.email;

```

</details>

Delete duplicates

Problem: Given a users table with possible duplicate email addresses, delete all but one of the duplicate rows.

<details>
<summary>Click to expand answer</summary>

```SQL
DELETE FROM users
WHERE id NOT IN (
  SELECT MIN(id)
  FROM users
  GROUP BY email
);

```

</details>

Nth highest salary (classic)

Problem: Table employees(salary INT). Return the 3rd highest salary (or NULL if not exists).

<details>
<summary>Click to expand answer</summary>

```SQL
SELECT DISTINCT salary
FROM employees e
ORDER BY salary DESC
LIMIT 1 OFFSET 2;

```

</details>

all records having 3rd hightest salary

<details>
<summary>Click to expand answer</summary>

```SQL
SELECT *
FROM employees e
WHERE e.salary = (
  SELECT DISTINCT salary
  FROM employees
  ORDER BY salary DESC
  LIMIT 1 OFFSET 2
);

```

</details>

problems to practice

<details>
<summary>Click to expand answer</summary>

```md
Problem Pattern(s) What to practice / twist
Word Break / Word Break II DP (string) + backtracking Count / list all valid splits
Jump Game / Jump Game II Greedy / DP Minimum jumps, decide greedy vs dp
Minimum Number of Platforms Greedy / sorting Use sort + scanning
Rotting Oranges BFS Multi-source BFS, grid
Word Ladder BFS State as word, transitions by changing letters
N-Queens / Sudoku / Permutations Backtracking Prune early, use bitmask
Longest Increasing Subsequence (LIS) DP O(n²) then optimize to O(n log n)
Sliding Window: Longest Substring Without Repeating Two-pointer / sliding window Maintain frequency map, expand/shrink window
Path in grid with obstacles / shortest path BFS / Dijkstra Grid as graph, weights if present
Coin Change / Integer Partition DP (count ways) 1D or 2D DP, unlimited coins or exact count
```

</details>

implement a Hashmap

<details>
<summary>Click to expand answer</summary>

```java
public static class MyHashMap<K, V> {
        static class Entry<K, V> {
            K key;
            V value;
            Entry<K, V> next;

            Entry(K key, V value) {
                this.key = key;
                this.value = value;
            }
        }

        private final int SIZE = 16; // initial bucket size
        private Entry<K, V>[] table;

        public MyHashMap() {
            table = new Entry[SIZE];
        }

        private int hash(K key) {
            return (key == null) ? 0 : Math.abs(key.hashCode() % SIZE);
        }

        public void put(K key, V value) {
            int index = hash(key);
            Entry<K, V> newEntry = new Entry<>(key, value);

            if (table[index] == null) {
                table[index] = newEntry;
            } else {
                Entry<K, V> curr = table[index];
                Entry<K, V> prev = null;
                while (curr != null) {
                    if (curr.key.equals(key)) {
                        curr.value = value; // update existing
                        return;
                    }
                    prev = curr;
                    curr = curr.next;
                }
                prev.next = newEntry; // append at end
            }
        }

        public V get(K key) {
            int index = hash(key);
            Entry<K, V> curr = table[index];
            while (curr != null) {
                if (curr.key.equals(key))
                    return curr.value;
                curr = curr.next;
            }
            return null;
        }

        public void remove(K key) {
            int index = hash(key);
            Entry<K, V> curr = table[index];
            Entry<K, V> prev = null;

            while (curr != null) {
                if (curr.key.equals(key)) {
                    if (prev == null)
                        table[index] = curr.next;
                    else
                        prev.next = curr.next;
                    return;
                }
                prev = curr;
                curr = curr.next;
            }
        }
    }
```

</details>

Variant of Two Sum where all pairs had to be returned (e.g., LeetCode-style: Find all pairs that sum to a target)

<details>
<summary>Click to expand answer</summary>

```java

public static List<int[]> findPairs(int[] nums, int target) {
        Set<Integer> seen = new HashSet<>();
        List<int[]> result = new ArrayList<>();

        for (int num : nums) {
            int complement = target - num;
            if (seen.contains(complement)) {
                result.add(new int[]{complement, num});
            }
            seen.add(num);
        }

        return result;
    }

```

</details>

astroid collision

<details>
<summary>Click to expand answer</summary>

```java
public int[] asteroidCollision(int[] asteroids) {
        Stack<Integer> stack = new Stack<>();

        for (int a : asteroids) {
            boolean destroyed = false;

            while (!stack.isEmpty() && a < 0 && stack.peek() > 0) {
                if (Math.abs(a) > stack.peek()) {
                    stack.pop(); // top explodes
                    continue;
                } else if (Math.abs(a) == stack.peek()) {
                    stack.pop(); // both explode
                }
                destroyed = true; // current explodes
                break;
            }

            if (!destroyed) stack.push(a);
        }

        // convert stack to array
        int[] res = new int[stack.size()];
        for (int i = stack.size() - 1; i >= 0; i--) {
            res[i] = stack.pop();
        }
        return res;
    }
```

</details>
