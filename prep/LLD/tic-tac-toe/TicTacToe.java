import java.util.*;

/**
 * TIC-TAC-TOE LOW LEVEL DESIGN
 * 
 * DESIGN PATTERNS USED:
 * 1. Strategy Pattern - MoveStrategy (different move algorithms)
 * 2. Factory Pattern - PlayerFactory (creates different player types)
 * 3. Template Method - Player abstract class (common structure, specific
 * implementations)
 * 
 * SOLID PRINCIPLES:
 * - Single Responsibility: Each class has one clear purpose
 * - Open/Closed: Extensible via strategies and factories
 * - Liskov Substitution: HumanPlayer/BotPlayer interchangeable
 * - Dependency Inversion: GameController depends on Player abstraction
 */

// ----- ENUMS -----
enum Symbol {
    X, O, EMPTY; // Represents game symbols
}

// ----- PLAYER (Template Method Pattern) -----
/**
 * Abstract Player class - defines common structure for all players
 * Template Method Pattern: Common behavior defined here, specific move logic in
 * subclasses
 * Strategy Pattern: Uses MoveStrategy for flexible move algorithms
 */
abstract class Player {
    protected String name;
    protected Symbol symbol;
    protected MoveStrategy moveStrategy; // Strategy pattern - delegates move logic

    public Player(String name, Symbol symbol, MoveStrategy moveStrategy) {
        this.name = name;
        this.symbol = symbol;
        this.moveStrategy = moveStrategy;
    }

    // Template method - subclasses implement specific behavior
    public abstract int[] makeMove(Board board);

    public Symbol getSymbol() {
        return symbol;
    }

    public String getName() {
        return name;
    }
}

// ----- HUMAN PLAYER -----
/**
 * HumanPlayer - gets moves from console input
 * Uses ConsoleMoveStrategy for user interaction
 */
class HumanPlayer extends Player {
    private Scanner sc = new Scanner(System.in);

    public HumanPlayer(String name, Symbol symbol) {
        super(name, symbol, new ConsoleMoveStrategy()); // Inject console strategy
    }

    @Override
    public int[] makeMove(Board board) {
        return moveStrategy.getMove(board); // Delegate to strategy
    }
}

// ----- BOT PLAYER -----
/**
 * BotPlayer - makes automatic moves
 * Uses RandomMoveStrategy for AI logic (can be extended to MinMax, etc.)
 */
class BotPlayer extends Player {
    public BotPlayer(String name, Symbol symbol) {
        super(name, symbol, new RandomMoveStrategy()); // Inject random strategy
    }

    @Override
    public int[] makeMove(Board board) {
        return moveStrategy.getMove(board); // Delegate to strategy
    }
}

// ----- STRATEGY PATTERN -----
/**
 * Strategy Pattern: Defines family of algorithms for making moves
 * Benefits: Easy to add new strategies (MinMax, AlphaBeta) without modifying
 * existing code
 * Open/Closed Principle: Open for extension, closed for modification
 */
interface MoveStrategy {
    int[] getMove(Board board); // Returns [row, col] for next move
}

/**
 * ConsoleMoveStrategy - gets move from user input
 */
class ConsoleMoveStrategy implements MoveStrategy {
    private Scanner sc = new Scanner(System.in);

    public int[] getMove(Board board) {
        System.out.print("Enter row and col (0-based): ");
        return new int[] { sc.nextInt(), sc.nextInt() };
    }
}

/**
 * RandomMoveStrategy - picks random available move
 * Can be extended to MinMaxStrategy, AlphaBetaStrategy for smarter AI
 */
class RandomMoveStrategy implements MoveStrategy {
    public int[] getMove(Board board) {
        List<int[]> moves = board.getAvailableMoves();
        return moves.get(new Random().nextInt(moves.size()));
    }
}

// ----- BOARD -----
/**
 * Board - manages game state and win detection
 * Single Responsibility: Only handles board operations
 * Supports NxN board (not just 3x3) for extensibility
 */
class Board {
    private Symbol[][] grid;
    private int size;

    public Board(int size) {
        this.size = size;
        grid = new Symbol[size][size];
        // Initialize all cells to EMPTY
        for (int i = 0; i < size; i++)
            Arrays.fill(grid[i], Symbol.EMPTY);
    }

    /**
     * Attempts to place a symbol at given position
     * 
     * @return true if move is valid and placed, false otherwise
     */
    public boolean makeMove(int r, int c, Symbol s) {
        // Validate bounds and check if cell is empty
        if (r < 0 || c < 0 || r >= size || c >= size || grid[r][c] != Symbol.EMPTY)
            return false;
        grid[r][c] = s;
        return true;
    }

    /**
     * Checks if board is completely filled
     */
    public boolean isFull() {
        return getAvailableMoves().isEmpty();
    }

    /**
     * Returns list of all empty cells
     * Used by bot strategies to determine valid moves
     */
    public List<int[]> getAvailableMoves() {
        List<int[]> list = new ArrayList<>();
        for (int i = 0; i < size; i++)
            for (int j = 0; j < size; j++)
                if (grid[i][j] == Symbol.EMPTY)
                    list.add(new int[] { i, j });
        return list;
    }

    /**
     * Checks for winner by examining rows, columns, and diagonals
     * 
     * @return winning Symbol or EMPTY if no winner yet
     */
    public Symbol checkWinner() {
        // Check all rows and columns
        for (int i = 0; i < size; i++) {
            // Check row i
            if (grid[i][0] != Symbol.EMPTY && allEqual(grid[i]))
                return grid[i][0];

            // Check column i
            Symbol colSym = grid[0][i];
            if (colSym != Symbol.EMPTY) {
                boolean all = true;
                for (int j = 1; j < size; j++)
                    if (grid[j][i] != colSym)
                        all = false;
                if (all)
                    return colSym;
            }
        }

        // Check both diagonals
        Symbol d1 = grid[0][0], d2 = grid[0][size - 1];
        boolean win1 = d1 != Symbol.EMPTY, win2 = d2 != Symbol.EMPTY;
        for (int i = 1; i < size; i++) {
            if (grid[i][i] != d1)
                win1 = false; // Main diagonal (top-left to bottom-right)
            if (grid[i][size - i - 1] != d2)
                win2 = false; // Anti-diagonal (top-right to bottom-left)
        }
        if (win1)
            return d1;
        if (win2)
            return d2;
        return Symbol.EMPTY; // No winner yet
    }

    /**
     * Helper method to check if all symbols in a row are equal
     */
    private boolean allEqual(Symbol[] row) {
        for (Symbol s : row)
            if (s != row[0])
                return false;
        return true;
    }

    /**
     * Displays current board state
     */
    public void print() {
        for (Symbol[] row : grid) {
            for (Symbol s : row)
                System.out.print((s == Symbol.EMPTY ? "_" : s) + " ");
            System.out.println();
        }
    }
}

// ----- FACTORY PATTERN -----
/**
 * Factory Pattern: Centralizes object creation logic
 * Benefits:
 * - Encapsulates player creation complexity
 * - Easy to add new player types without changing client code
 * - Single place to modify instantiation logic
 */
class PlayerFactory {
    /**
     * Creates appropriate player based on type
     * 
     * @param type   "human" or "bot"
     * @param name   player name
     * @param symbol X or O
     * @return Player instance
     */
    public static Player createPlayer(String type, String name, Symbol symbol) {
        if ("human".equalsIgnoreCase(type))
            return new HumanPlayer(name, symbol);
        if ("bot".equalsIgnoreCase(type))
            return new BotPlayer(name, symbol);
        throw new IllegalArgumentException("Invalid player type: " + type);
    }
}

// ----- GAME CONTROLLER -----
/**
 * GameController - orchestrates the game flow
 * Single Responsibility: Manages game loop and turn switching
 * Dependency Inversion: Depends on Player abstraction, not concrete classes
 */
class GameController {
    private Board board;
    private Player p1, p2;
    private Player current;

    public GameController(Player p1, Player p2, int size) {
        this.p1 = p1;
        this.p2 = p2;
        this.current = p1; // Player 1 starts first
        this.board = new Board(size);
    }

    /**
     * Main game loop - handles turns, validation, and win detection
     */
    public void start() {
        while (true) {
            // Display board and current player info
            board.print();
            System.out.println(current.getName() + "'s turn (" + current.getSymbol() + ")");

            // Get move from current player (human or bot)
            int[] move = current.makeMove(board);

            // Validate and place move
            if (!board.makeMove(move[0], move[1], current.getSymbol())) {
                System.out.println("Invalid move. Try again!");
                continue; // Don't switch turns on invalid move
            }

            // Check for winner
            Symbol winner = board.checkWinner();
            if (winner != Symbol.EMPTY) {
                board.print();
                System.out.println("Winner: " + current.getName());
                return; // Game over
            }

            // Check for draw
            if (board.isFull()) {
                board.print();
                System.out.println("It's a Draw!");
                return; // Game over
            }

            // Switch turns
            current = (current == p1) ? p2 : p1;
        }
    }
}

// ----- MAIN -----
/**
 * Main class - entry point for the game
 * Demonstrates usage of all design patterns:
 * - Factory to create players
 * - Strategy pattern injected into players
 * - Template method for player behavior
 */
public class TicTacToe {
    public static void main(String[] args) {
        // Use Factory pattern to create players
        Player p1 = PlayerFactory.createPlayer("human", "Alice", Symbol.X);
        Player p2 = PlayerFactory.createPlayer("bot", "CPU", Symbol.O);

        // Start game with 3x3 board (can be changed to NxN)
        new GameController(p1, p2, 3).start();

        // EXTENSIBILITY EXAMPLES:
        // 1. Add MinMax strategy: new BotPlayer("SmartBot", Symbol.O, new
        // MinMaxStrategy())
        // 2. Larger board: new GameController(p1, p2, 5).start()
        // 3. Bot vs Bot: PlayerFactory.createPlayer("bot", "Bot1", Symbol.X)
    }
}
