import java.util.*;

/**
 * Snake Game LLD - Interview Ready Implementation
 * Design Patterns: Command Pattern, Encapsulation
 * Features: Visual matrix display, collision detection, score tracking
 */

// Position value object - immutable coordinate representation
class Position {
    final int x, y;

    Position(int x, int y) {
        this.x = x;
        this.y = y;
    }

    public boolean equals(Object o) {
        if (!(o instanceof Position))
            return false;
        Position p = (Position) o;
        return x == p.x && y == p.y;
    }

    public int hashCode() {
        return Objects.hash(x, y);
    }
}

// Direction enum with delta values for movement calculation
enum Direction {
    UP(0, -1), DOWN(0, 1), LEFT(-1, 0), RIGHT(1, 0);

    final int dx, dy;

    Direction(int dx, int dy) {
        this.dx = dx;
        this.dy = dy;
    }
}

// Board manages game boundaries and food spawning
class Board {
    private final int width, height;
    private Position food;

    Board(int width, int height) {
        this.width = width;
        this.height = height;
        spawnFood();
    }

    boolean isInside(Position p) {
        return p.x >= 0 && p.x < width && p.y >= 0 && p.y < height;
    }

    Position getFood() {
        return food;
    }

    // Spawn food at random position (can be improved to avoid snake body)
    void spawnFood() {
        food = new Position(new Random().nextInt(width), new Random().nextInt(height));
    }

    int getWidth() {
        return width;
    }

    int getHeight() {
        return height;
    }
}

// Snake entity with movement and collision logic
class Snake {
    private final Deque<Position> body = new LinkedList<>();
    private Direction dir = Direction.RIGHT;

    Snake(Position start) {
        body.add(start);
    }

    Position getHead() {
        return body.peekFirst();
    }

    Direction getDirection() {
        return dir;
    }

    Set<Position> getBodySet() {
        return new HashSet<>(body);
    }

    // Prevent 180-degree turns (snake can't reverse into itself)
    void setDirection(Direction d) {
        if ((dir == Direction.UP && d == Direction.DOWN) ||
                (dir == Direction.DOWN && d == Direction.UP) ||
                (dir == Direction.LEFT && d == Direction.RIGHT) ||
                (dir == Direction.RIGHT && d == Direction.LEFT))
            return;
        dir = d;
    }

    // Move snake: add new head, remove tail unless growing
    void move(boolean grow) {
        Position head = getHead();
        body.addFirst(new Position(head.x + dir.dx, head.y + dir.dy));
        if (!grow)
            body.removeLast();
    }

    // Check if head collides with body
    boolean hasSelfCollision() {
        Position head = getHead();
        return new ArrayList<>(body).subList(1, body.size()).contains(head);
    }
}

// Command pattern for input handling
interface Command {
    void execute(Snake snake);
}

class ChangeDirectionCommand implements Command {
    private final Direction dir;

    ChangeDirectionCommand(Direction dir) {
        this.dir = dir;
    }

    public void execute(Snake snake) {
        snake.setDirection(dir);
    }
}

// Main game engine with update loop and rendering
class SnakeGame {
    private final Board board;
    private final Snake snake;
    private boolean gameOver = false;
    private int score = 0;

    SnakeGame(int width, int height) {
        this.board = new Board(width, height);
        this.snake = new Snake(new Position(width / 2, height / 2));
    }

    void update() {
        if (gameOver)
            return;

        Position nextHead = new Position(
                snake.getHead().x + snake.getDirection().dx,
                snake.getHead().y + snake.getDirection().dy);

        // Check wall collision or self collision
        if (!board.isInside(nextHead) || snake.hasSelfCollision()) {
            gameOver = true;
            return;
        }

        boolean ateFood = nextHead.equals(board.getFood());
        snake.move(ateFood);

        if (ateFood) {
            score++;
            board.spawnFood();
        }
    }

    void processCommand(Command cmd) {
        cmd.execute(snake);
    }

    boolean isGameOver() {
        return gameOver;
    }

    // Visual matrix rendering: O = snake head, o = body, * = food
    void render() {
        clearScreen();
        Set<Position> bodySet = snake.getBodySet();
        Position head = snake.getHead();
        Position food = board.getFood();

        System.out.println("╔" + "═".repeat(board.getWidth() * 2) + "╗");
        for (int y = 0; y < board.getHeight(); y++) {
            System.out.print("║");
            for (int x = 0; x < board.getWidth(); x++) {
                Position p = new Position(x, y);
                if (p.equals(head))
                    System.out.print("O ");
                else if (bodySet.contains(p))
                    System.out.print("o ");
                else if (p.equals(food))
                    System.out.print("* ");
                else
                    System.out.print("  ");
            }
            System.out.println("║");
        }
        System.out.println("╚" + "═".repeat(board.getWidth() * 2) + "╝");
        System.out.println("Score: " + score + " | Controls: W/A/S/D | Q to quit");
        if (gameOver)
            System.out.println(">>> GAME OVER! Final Score: " + score + " <<<");
    }

    // Clear console for smooth rendering
    void clearScreen() {
        System.out.print("\033[H\033[2J");
        System.out.flush();
    }
}

// Main class - game loop and input handling
public class Snakeapp {
    public static void main(String[] args) {
        SnakeGame game = new SnakeGame(15, 10);
        Scanner sc = new Scanner(System.in);

        System.out.println("=== SNAKE GAME ===");
        System.out.println("Press ENTER after each move...");
        // try { Thread.sleep(1500); } catch (InterruptedException e) {}

        while (!game.isGameOver()) {
            game.render();
            String input = sc.nextLine().toUpperCase();

            // Map input to command
            Command cmd = null;
            switch (input) {
                case "W":
                    cmd = new ChangeDirectionCommand(Direction.UP);
                    break;
                case "S":
                    cmd = new ChangeDirectionCommand(Direction.DOWN);
                    break;
                case "A":
                    cmd = new ChangeDirectionCommand(Direction.LEFT);
                    break;
                case "D":
                    cmd = new ChangeDirectionCommand(Direction.RIGHT);
                    break;
                case "Q":
                    return;
            }

            if (cmd != null)
                game.processCommand(cmd);
            game.update();
        }

        game.render(); // Show final state
        sc.close();
    }
}
