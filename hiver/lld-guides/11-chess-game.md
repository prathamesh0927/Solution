# Design Chess Game

**Role:** SDE-2 | **Year:** Nov 2024 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Two-player game** (local or online)
- **Valid moves** for each piece type
- **Check/Checkmate** detection
- **Special moves**: Castling, En Passant, Pawn Promotion
- **Move history** and undo
- **Timer** (optional: blitz, rapid)

### Non-Functional Requirements
- Fast move validation (<10ms)
- Support 1000+ concurrent games
- Persist game state

### Assumptions
- Standard 8x8 board
- Standard chess rules (FIDE)
- No AI opponent (focus on game logic)

---

## 2. Entities & Data Models

```java
class Game {
    String id;
    Player whitePlayer;
    Player blackPlayer;
    Board board;
    GameStatus status;  // IN_PROGRESS, CHECKMATE, STALEMATE, DRAW
    PlayerColor currentTurn;
    List<Move> moveHistory;
    LocalDateTime startTime;
}

class Board {
    Piece[][] squares;  // 8x8 array
    
    public Piece getPiece(Position pos);
    public void setPiece(Position pos, Piece piece);
}

class Position {
    int row;     // 0-7
    int col;     // 0-7
    
    public String toChessNotation() {
        return (char)('a' + col) + String.valueOf(8 - row);  // "e4"
    }
}

abstract class Piece {
    PieceType type;
    PlayerColor color;
    Position position;
    boolean hasMoved;  // For castling, en passant
    
    abstract List<Position> getValidMoves(Board board);
    abstract boolean canMove(Board board, Position to);
}

class King extends Piece {
    public List<Position> getValidMoves(Board board) {
        // One square in any direction
        // Check for castling
    }
}

class Queen extends Piece {
    public List<Position> getValidMoves(Board board) {
        // Combination of Rook + Bishop
    }
}

// Similar for Rook, Bishop, Knight, Pawn

class Move {
    Position from;
    Position to;
    Piece piece;
    Piece capturedPiece;
    MoveType type;  // NORMAL, CASTLING, EN_PASSANT, PROMOTION
    LocalDateTime timestamp;
}

enum PieceType { KING, QUEEN, ROOK, BISHOP, KNIGHT, PAWN }
enum PlayerColor { WHITE, BLACK }
enum GameStatus { IN_PROGRESS, CHECKMATE, STALEMATE, DRAW, RESIGNED }
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ChessService {
    Game createGame(String player1Id, String player2Id);
    boolean makeMove(String gameId, String playerId, Position from, Position to);
    List<Position> getValidMoves(String gameId, Position from);
    GameStatus getGameStatus(String gameId);
    boolean resign(String gameId, String playerId);
}
```

### Flow: Make Move
1. Validate it's player's turn
2. Get piece at 'from' position
3. Validate piece belongs to player
4. **Check if move is valid**:
   - Piece-specific rules
   - Path not blocked
   - Not moving into check
5. **Execute move**:
   - Update board
   - Capture opponent piece (if any)
   - Handle special moves
6. **Check game state**:
   - Is opponent in check?
   - Is it checkmate/stalemate?
7. Switch turn
8. Save move to history

### Flow: Validate Move
```java
public boolean isValidMove(Board board, Position from, Position to) {
    Piece piece = board.getPiece(from);
    
    // Basic validation
    if (!piece.canMove(board, to)) return false;
    
    // Check if path is clear (for sliding pieces)
    if (!isPathClear(board, from, to)) return false;
    
    // Simulate move and check if king is in check
    Board tempBoard = board.clone();
    tempBoard.movePiece(from, to);
    if (isKingInCheck(tempBoard, piece.color)) return false;
    
    return true;
}
```

### Flow: Check Detection
```java
public boolean isKingInCheck(Board board, PlayerColor color) {
    Position kingPos = board.findKing(color);
    
    // Check if any opponent piece can attack king
    for (Piece opponentPiece : board.getPieces(color.opposite())) {
        if (opponentPiece.canMove(board, kingPos)) {
            return true;
        }
    }
    return false;
}
```

### Flow: Checkmate Detection
```java
public boolean isCheckmate(Board board, PlayerColor color) {
    if (!isKingInCheck(board, color)) return false;
    
    // Try all possible moves for all pieces
    for (Piece piece : board.getPieces(color)) {
        for (Position move : piece.getValidMoves(board)) {
            Board tempBoard = board.clone();
            tempBoard.movePiece(piece.position, move);
            
            // If any move gets out of check, not checkmate
            if (!isKingInCheck(tempBoard, color)) {
                return false;
            }
        }
    }
    return true;  // No valid moves, checkmate
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE games (
    id VARCHAR(36) PRIMARY KEY,
    white_player_id VARCHAR(36),
    black_player_id VARCHAR(36),
    status ENUM('IN_PROGRESS', 'CHECKMATE', 'STALEMATE', 'DRAW', 'RESIGNED'),
    current_turn ENUM('WHITE', 'BLACK'),
    board_state TEXT,  -- JSON representation
    start_time TIMESTAMP,
    end_time TIMESTAMP
);

CREATE TABLE moves (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    game_id VARCHAR(36),
    move_number INT,
    player_color ENUM('WHITE', 'BLACK'),
    from_position VARCHAR(2),  -- "e2"
    to_position VARCHAR(2),    -- "e4"
    piece_type VARCHAR(10),
    captured_piece VARCHAR(10),
    move_type VARCHAR(20),
    timestamp TIMESTAMP,
    INDEX idx_game (game_id, move_number)
);

-- Get game state
SELECT * FROM games WHERE id = ?;

-- Get move history
SELECT * FROM moves
WHERE game_id = ?
ORDER BY move_number;

-- Get active games for player
SELECT * FROM games
WHERE (white_player_id = ? OR black_player_id = ?)
  AND status = 'IN_PROGRESS';

-- Player statistics
SELECT 
    COUNT(CASE WHEN status = 'CHECKMATE' AND 
          ((current_turn = 'BLACK' AND white_player_id = ?) OR 
           (current_turn = 'WHITE' AND black_player_id = ?)) THEN 1 END) as wins,
    COUNT(*) as total_games
FROM games
WHERE white_player_id = ? OR black_player_id = ?;
```

---

## 5. Concurrency Handling

### Problem: Simultaneous Moves
**Scenario**: Both players try to move at same time

**Solution: Optimistic Locking**
```java
class Game {
    @Version
    int version;
    PlayerColor currentTurn;
}

@Transactional
public boolean makeMove(String gameId, String playerId, Move move) {
    Game game = gameRepo.findById(gameId);
    
    // Validate turn
    if (!isPlayerTurn(game, playerId)) {
        throw new NotYourTurnException();
    }
    
    // Execute move
    game.board.movePiece(move.from, move.to);
    game.currentTurn = game.currentTurn.opposite();
    game.version++;
    
    gameRepo.save(game);  // Fails if version changed
    return true;
}
```

### Problem: Move Validation Race
**Solution: Lock Game Row**
```sql
SELECT * FROM games WHERE id = ? FOR UPDATE;
```

---

## 6. State & Validation Logic

### Game States
```
NULL → IN_PROGRESS (game created)
IN_PROGRESS → CHECKMATE (king captured)
IN_PROGRESS → STALEMATE (no valid moves, not in check)
IN_PROGRESS → DRAW (agreement, 50-move rule, repetition)
IN_PROGRESS → RESIGNED (player resigns)
```

### Validations
1. **Make Move**
   - Player's turn
   - Valid piece movement
   - Not moving into check
   - Destination not occupied by own piece

2. **Special Moves**
   - **Castling**: King and rook haven't moved, no pieces between, not in check
   - **En Passant**: Pawn moved 2 squares last turn, capture diagonally
   - **Promotion**: Pawn reaches opposite end

### Edge Cases
- **Stalemate**: No valid moves but not in check
- **Draw by repetition**: Same position 3 times
- **50-move rule**: 50 moves without capture or pawn move
- **Insufficient material**: K vs K, K+B vs K, etc.
- **Timeout**: Player runs out of time (if timed game)

---

## 7. Improvements

1. **AI Opponent**: Minimax with alpha-beta pruning
2. **Move Suggestions**: Highlight valid moves
3. **Undo/Redo**: Navigate move history
4. **Game Analysis**: Evaluate position strength
5. **Multiplayer Lobby**: Matchmaking system
6. **Spectator Mode**: Watch ongoing games
7. **Replay**: Replay completed games
8. **Opening Book**: Suggest common openings

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 10 min
- Move validation: 15 min
- Check/Checkmate: 10 min
- Concurrency: 8 min
- SQL: 7 min
- Edge cases: 5 min

### Key Points
- **Piece hierarchy** (abstract Piece class)
- **Move validation** (piece rules + check detection)
- **Checkmate detection** (try all moves)
- **Optimistic locking** for concurrent moves
- **Special moves** (castling, en passant, promotion)

### Common Mistakes
- Not checking for moving into check
- Missing special move rules
- Forgetting stalemate condition
- Not handling concurrent moves
- Overcomplicating with AI (focus on game logic)

### Design Patterns
- **Strategy Pattern**: Different move strategies per piece
- **Command Pattern**: Move as command (for undo)
- **State Pattern**: Game states
