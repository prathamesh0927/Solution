import java.util.*;

/**
 * CHESS GAME - LLD Interview Design
 * 
 * Design Patterns Used:
 * 1. STRATEGY PATTERN - Different move strategies for each piece type
 * 2. FACTORY PATTERN - PieceFactory creates pieces with appropriate strategies
 * 
 * Key Classes:
 * - Piece (abstract) - Base class for all chess pieces
 * - MoveStrategy (interface) - Strategy for piece movement
 * - Board - Manages 8x8 grid
 * - ChessGame - Game controller with turn management
 */

// ============ ENUMS ============
enum Color {
    WHITE, BLACK
}

enum PieceType {
    KING, QUEEN, ROOK, KNIGHT, BISHOP, PAWN
}

// ============ POSITION ============
class Position {
    int row, col;

    Position(int row, int col) {
        this.row = row;
        this.col = col;
    }

    @Override
    public boolean equals(Object o) {
        if (!(o instanceof Position))
            return false;
        Position p = (Position) o;
        return row == p.row && col == p.col;
    }

    @Override
    public int hashCode() {
        return Objects.hash(row, col);
    }
}

// ============ STRATEGY PATTERN ============
interface MoveStrategy {
    List<Position> getValidMoves(Position from, Board board, Color color);
}

// Simple strategy implementations (can be explained conceptually in interview)
class LinearMoveStrategy implements MoveStrategy {
    private int[][] directions;

    LinearMoveStrategy(int[][] directions) {
        this.directions = directions;
    }

    public List<Position> getValidMoves(Position from, Board board, Color color) {
        List<Position> moves = new ArrayList<>();
        for (int[] dir : directions) {
            int r = from.row + dir[0], c = from.col + dir[1];
            while (board.isValid(r, c)) {
                Piece piece = board.getPiece(r, c);
                if (piece == null) {
                    moves.add(new Position(r, c));
                } else {
                    if (piece.color != color)
                        moves.add(new Position(r, c));
                    break;
                }
                r += dir[0];
                c += dir[1];
            }
        }
        return moves;
    }
}

class KnightMoveStrategy implements MoveStrategy {
    public List<Position> getValidMoves(Position from, Board board, Color color) {
        List<Position> moves = new ArrayList<>();
        int[][] offsets = { { 2, 1 }, { 2, -1 }, { -2, 1 }, { -2, -1 }, { 1, 2 }, { 1, -2 }, { -1, 2 }, { -1, -2 } };
        for (int[] offset : offsets) {
            int r = from.row + offset[0], c = from.col + offset[1];
            if (board.isValid(r, c)) {
                Piece piece = board.getPiece(r, c);
                if (piece == null || piece.color != color) {
                    moves.add(new Position(r, c));
                }
            }
        }
        return moves;
    }
}

// ============ PIECE ============
abstract class Piece {
    protected Color color;
    protected PieceType type;
    protected MoveStrategy moveStrategy;

    Piece(Color color, PieceType type, MoveStrategy strategy) {
        this.color = color;
        this.type = type;
        this.moveStrategy = strategy;
    }

    public List<Position> getValidMoves(Position from, Board board) {
        return moveStrategy.getValidMoves(from, board, color);
    }

    public Color getColor() {
        return color;
    }

    public PieceType getType() {
        return type;
    }

    @Override
    public String toString() {
        return color.toString().charAt(0) + type.toString().substring(0, 1);
    }
}

// ============ FACTORY PATTERN ============
class PieceFactory {
    public static Piece createPiece(PieceType type, Color color) {
        MoveStrategy strategy;
        switch (type) {
            case ROOK:
                strategy = new LinearMoveStrategy(new int[][] { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } });
                break;
            case BISHOP:
                strategy = new LinearMoveStrategy(new int[][] { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } });
                break;
            case QUEEN:
                strategy = new LinearMoveStrategy(new int[][] { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 },
                        { 1, -1 }, { -1, 1 }, { -1, -1 } });
                break;
            case KNIGHT:
                strategy = new KnightMoveStrategy();
                break;
            case KING:
                strategy = new LinearMoveStrategy(new int[][] { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 },
                        { 1, -1 }, { -1, 1 }, { -1, -1 } }) {
                    @Override
                    public List<Position> getValidMoves(Position from, Board board, Color color) {
                        List<Position> moves = super.getValidMoves(from, board, color);
                        return moves.isEmpty() ? moves : moves.subList(0, Math.min(8, moves.size())); // King moves only
                                                                                                      // 1 step
                    }
                };
                break;
            case PAWN:
                strategy = (from, board, pieceColor) -> {
                    List<Position> moves = new ArrayList<>();
                    int dir = (pieceColor == Color.WHITE) ? -1 : 1;
                    int newRow = from.row + dir;
                    // Forward move
                    if (board.isValid(newRow, from.col) && board.getPiece(newRow, from.col) == null) {
                        moves.add(new Position(newRow, from.col));
                    }
                    // Diagonal captures
                    for (int dc : new int[] { -1, 1 }) {
                        int newCol = from.col + dc;
                        if (board.isValid(newRow, newCol)) {
                            Piece piece = board.getPiece(newRow, newCol);
                            if (piece != null && piece.color != pieceColor) {
                                moves.add(new Position(newRow, newCol));
                            }
                        }
                    }
                    return moves;
                };
                break;
            default:
                throw new IllegalArgumentException("Unknown piece type");
        }

        return new Piece(color, type, strategy) {
        };
    }
}

// ============ BOARD ============
class Board {
    private Piece[][] grid = new Piece[8][8];

    public boolean isValid(int row, int col) {
        return row >= 0 && row < 8 && col >= 0 && col < 8;
    }

    public Piece getPiece(int row, int col) {
        return grid[row][col];
    }

    public void setPiece(int row, int col, Piece piece) {
        grid[row][col] = piece;
    }

    public void display() {
        System.out.println("  0  1  2  3  4  5  6  7");
        for (int i = 0; i < 8; i++) {
            System.out.print(i + " ");
            for (int j = 0; j < 8; j++) {
                System.out.print((grid[i][j] == null ? "--" : grid[i][j]) + " ");
            }
            System.out.println();
        }
    }
}

// ============ GAME CONTROLLER ============
class ChessGame {
    private Board board;
    private Color currentTurn;

    public ChessGame() {
        board = new Board();
        currentTurn = Color.WHITE;
        initializeBoard();
    }

    private void initializeBoard() {
        // Pawns
        for (int i = 0; i < 8; i++) {
            board.setPiece(1, i, PieceFactory.createPiece(PieceType.PAWN, Color.BLACK));
            board.setPiece(6, i, PieceFactory.createPiece(PieceType.PAWN, Color.WHITE));
        }
        // Rooks
        board.setPiece(0, 0, PieceFactory.createPiece(PieceType.ROOK, Color.BLACK));
        board.setPiece(0, 7, PieceFactory.createPiece(PieceType.ROOK, Color.BLACK));
        board.setPiece(7, 0, PieceFactory.createPiece(PieceType.ROOK, Color.WHITE));
        board.setPiece(7, 7, PieceFactory.createPiece(PieceType.ROOK, Color.WHITE));
        // Knights
        board.setPiece(0, 1, PieceFactory.createPiece(PieceType.KNIGHT, Color.BLACK));
        board.setPiece(0, 6, PieceFactory.createPiece(PieceType.KNIGHT, Color.BLACK));
        board.setPiece(7, 1, PieceFactory.createPiece(PieceType.KNIGHT, Color.WHITE));
        board.setPiece(7, 6, PieceFactory.createPiece(PieceType.KNIGHT, Color.WHITE));
        // Kings
        board.setPiece(0, 4, PieceFactory.createPiece(PieceType.KING, Color.BLACK));
        board.setPiece(7, 4, PieceFactory.createPiece(PieceType.KING, Color.WHITE));
    }

    public boolean makeMove(Position from, Position to) {
        Piece piece = board.getPiece(from.row, from.col);

        // Validation
        if (piece == null || piece.getColor() != currentTurn) {
            System.out.println("Invalid move: Not your piece");
            return false;
        }

        List<Position> validMoves = piece.getValidMoves(from, board);
        if (!validMoves.contains(to)) {
            System.out.println("Invalid move: Illegal move for this piece");
            return false;
        }

        // Execute move
        board.setPiece(to.row, to.col, piece);
        board.setPiece(from.row, from.col, null);

        // Switch turn
        currentTurn = (currentTurn == Color.WHITE) ? Color.BLACK : Color.WHITE;
        return true;
    }

    public void display() {
        board.display();
        System.out.println("Current turn: " + currentTurn);
    }
}

// ============ MAIN ============
public class Chess {
    public static void main(String[] args) {
        ChessGame game = new ChessGame();

        System.out.println("=== Initial Board ===");
        game.display();

        System.out.println("\n=== Move 1: White Pawn (6,0) -> (5,0) ===");
        game.makeMove(new Position(6, 0), new Position(5, 0));
        game.display();

        System.out.println("\n=== Move 2: Black Pawn (1,0) -> (2,0) ===");
        game.makeMove(new Position(1, 0), new Position(2, 0));
        game.display();

        System.out.println("\n=== Move 3: White Knight (7,1) -> (5,2) ===");
        game.makeMove(new Position(7, 1), new Position(5, 2));
        game.display();
    }
}
