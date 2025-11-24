import java.util.*;

/**
 * AUTOCOMPLETE SYSTEM - LLD Interview Solution
 * 
 * Design Patterns Implemented:
 * 1. Strategy Pattern - Different suggestion algorithms (Trie, HashMap, etc.)
 * 2. Factory Pattern - Creates appropriate strategy instances
 * 3. Singleton Pattern - Single instance of word repository
 * 
 * SOLID Principles:
 * - Single Responsibility: Each class has one clear purpose
 * - Open/Closed: Easy to add new strategies without modifying existing code
 * - Liskov Substitution: All strategies are interchangeable
 * - Interface Segregation: Focused interfaces
 * - Dependency Inversion: Depends on abstractions (SuggestionStrategy interface)
 * 
 * Time Complexity: O(p + n) where p = prefix length, n = matching words
 * Space Complexity: O(total characters in all words)
 */

// ============= STRATEGY PATTERN =============
/**
 * Strategy Interface - Allows different suggestion algorithms
 * Interview Tip: Mention this enables easy extension (e.g., fuzzy search,
 * ranked suggestions)
 **/
interface SuggestionStrategy {
    List<String> getSuggestions(String prefix);
}

// ============= TRIE DATA STRUCTURE =============
/**
 * Trie Node - Building block of prefix tree
 * Interview Tip: Explain why Trie is optimal for prefix matching (O(p) lookup)
 */
class TrieNode {
    Map<Character, TrieNode> children = new HashMap<>();
    boolean isWordEnd = false;
    String word = null; // Store complete word at leaf for easy retrieval
}

/**
 * Trie - Efficient prefix tree for word storage and retrieval
 * Interview Tip: Discuss space-time tradeoff vs HashMap approach
 */
class Trie {
    private final TrieNode root = new TrieNode();

    // Insert word: O(m) where m = word length
    public void insert(String word) {
        TrieNode node = root;
        for (char c : word.toCharArray()) {
            node = node.children.computeIfAbsent(c, k -> new TrieNode());
        }
        node.isWordEnd = true;
        node.word = word;
    }

    // Search all words with given prefix: O(p + n) where p = prefix length, n =
    // results
    public List<String> searchPrefix(String prefix) {
        TrieNode node = root;

        // Navigate to prefix end
        for (char c : prefix.toCharArray()) {
            node = node.children.get(c);
            if (node == null)
                return Collections.emptyList();
        }

        // Collect all words from this node
        List<String> results = new ArrayList<>();
        collectWords(node, results);
        return results;
    }

    // DFS to collect all words from current node
    private void collectWords(TrieNode node, List<String> results) {
        if (node.isWordEnd)
            results.add(node.word);
        for (TrieNode child : node.children.values()) {
            collectWords(child, results);
        }
    }
}

// ============= STRATEGY IMPLEMENTATIONS =============
/**
 * Trie-based Strategy - Fast prefix matching
 * Interview Tip: Mention alternative strategies (HashMap, Database, Cache)
 */
class TrieSuggestionStrategy implements SuggestionStrategy {
    private final Trie trie;

    public TrieSuggestionStrategy(Trie trie) {
        this.trie = trie;
    }

    @Override
    public List<String> getSuggestions(String prefix) {
        return trie.searchPrefix(prefix);
    }
}

// ============= FACTORY PATTERN =============
/**
 * Factory - Creates appropriate strategy based on type
 * Interview Tip: Explain how this supports Open/Closed Principle
 */
class SuggestionFactory {
    public static SuggestionStrategy createStrategy(String type, Trie trie) {
        switch (type.toLowerCase()) {
            case "trie":
                return new TrieSuggestionStrategy(trie);
            // Easy to add: case "fuzzy": return new FuzzySuggestionStrategy(trie);
            default:
                throw new IllegalArgumentException("Unsupported strategy: " + type);
        }
    }
}

// ============= SINGLETON PATTERN =============
/**
 * Word Repository - Single source of truth for word storage
 * Interview Tip: Discuss thread-safety (synchronized) and lazy initialization
 */
class WordRepository {
    private static volatile WordRepository instance; // volatile for thread-safety
    private final Trie trie = new Trie();

    private WordRepository() {
    } // Private constructor prevents direct instantiation

    // Thread-safe singleton with double-checked locking
    public static WordRepository getInstance() {
        if (instance == null) {
            synchronized (WordRepository.class) {
                if (instance == null) {
                    instance = new WordRepository();
                }
            }
        }
        return instance;
    }

    public void loadWords(List<String> words) {
        for (String word : words) {
            trie.insert(word.toLowerCase());
        }
    }

    public Trie getTrie() {
        return trie;
    }
}

// ============= CORE ENGINE =============
/**
 * Autocomplete Engine - Core business logic
 * Interview Tip: Highlight dependency injection (strategy passed in
 * constructor)
 */
class AutocompleteEngine {
    private final SuggestionStrategy strategy;

    public AutocompleteEngine(SuggestionStrategy strategy) {
        this.strategy = strategy; // Dependency Inversion Principle
    }

    public List<String> suggest(String prefix) {
        if (prefix == null || prefix.isEmpty()) {
            return Collections.emptyList();
        }
        return strategy.getSuggestions(prefix.toLowerCase());
    }
}

// ============= SERVICE LAYER =============
/**
 * Service Layer - Handles presentation logic
 * Interview Tip: Separates business logic from presentation (Single
 * Responsibility)
 */
class AutocompleteService {
    private final AutocompleteEngine engine;

    public AutocompleteService(AutocompleteEngine engine) {
        this.engine = engine;
    }

    public void displaySuggestions(String prefix) {
        List<String> suggestions = engine.suggest(prefix);
        if (suggestions.isEmpty()) {
            System.out.println("No suggestions for: '" + prefix + "'");
        } else {
            System.out.println("Suggestions for '" + prefix + "': " + suggestions);
        }
    }
}

// ============= DEMO =============
public class Autocomplete {
    public static void main(String[] args) {
        // 1. Initialize repository (Singleton Pattern)
        WordRepository repo = WordRepository.getInstance();
        repo.loadWords(Arrays.asList(
                "apple", "app", "application", "apply",
                "banana", "bat", "batch", "batman"));

        // 2. Create strategy using Factory Pattern
        SuggestionStrategy strategy = SuggestionFactory.createStrategy("trie", repo.getTrie());

        // 3. Build engine with strategy (Dependency Injection)
        AutocompleteEngine engine = new AutocompleteEngine(strategy);
        AutocompleteService service = new AutocompleteService(engine);

        // 4. Demo suggestions
        System.out.println("=== Autocomplete Demo ===\n");
        service.displaySuggestions("ap");
        service.displaySuggestions("bat");
        service.displaySuggestions("cat");
    }
}
