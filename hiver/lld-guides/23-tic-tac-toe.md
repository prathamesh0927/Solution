# Design Tic-Tac-Toe

**Role:** SDE-2 | **Year:** Nov 2023 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **2 players** (X and O)
- **3x3 board**
- **Make move** at valid position
- **Win detection** (3 in a row/column/diagonal)
- **Draw detection** (board full, no winner)
- **Turn management**

### Non-Functional Requirements
- Fast move validation (<1ms)
- Support multiple concurrent games

### Assumptions
- Local game (no networking)
- Standard rules
- No AI opponent

---

## 2. Entities & Data Models

```java
class Game {
    String id;
    Board board;
    Player player1;  // X
    Player player2;  // O
    Player currentPlayer;
    GameStatus status;
}

class Board {
    Cell[][] cells;  // 3x3 array
    
    public Board() {
        cells = new Cell[3][3];
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                cells[i][j] = new Cell(i, j);
            }
        }
    }
}

class Cell {
    int row;
    int col;
    Symbol symbol;  // X, O, or EMPTY
}

enum Symbol { X, O, EMPTY }
enum GameStatus { IN_PROGRESS, X_WON, O_WON, DRAW }

class Player {
    String id;
    String name;
    Symbol symbol;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface TicTacToeService {
    Game createGame(String player1Name, String player2Name);
    boolean makeMove(String gameId, int row, int col);
    GameStatus getStatus(String gameId);
    void resetGame(String gameId);
}
```

### Flow: Make Move
1. Validate it's player's turn
2. Validate position (0-2, 0-2)
3. Validate cell is empty
4. Place symbol (X or O)
5. **Check win condition**
6. **Check draw condition**
7. Switch turn
8. Return result

### Win Detection
```java
public boolean checkWin(Board board, Symbol symbol) {
    // Check rows
    for (int i = 0; i < 3; i++) {
        if (board.cells[i][0].symbol == symbol &&
            board.cells[i][1].symbol == symbol &&
            board.cells[i][2].symbol == symbol) {
            return true;
        }
    }
    
    // Check columns
    for (int j = 0; j < 3; j++) {
        if (board.cells[0][j].symbol == symbol &&
            board.cells[1][j].symbol == symbol &&
            board.cells[2][j].symbol == symbol) {
            return true;
        }
    }
    
    // Check diagonals
    if (board.cells[0][0].symbol == symbol &&
        board.cells[1][1].symbol == symbol &&
        board.cells[2][2].symbol == symbol) {
        return true;
    }
    
    if (board.cells[0][2].symbol == symbol &&
        board.cells[1][1].symbol == symbol &&
        board.cells[2][0].symbol == symbol) {
        return true;
    }
    
    return false;
}

public boolean checkDraw(Board board) {
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            if (board.cells[i][j].symbol == Symbol.EMPTY) {
                return false;  // Still empty cells
            }
        }
    }
    return true;  // Board full, no winner
}
```

### Complete Implementation
```java
public boolean makeMove(String gameId, int row, int col) {
    Game game = gameRepo.findById(gameId);
    
    // Validate game in progress
    if (game.status != GameStatus.IN_PROGRESS) {
        throw new GameOverException();
    }
    
    // Validate position
    if (row < 0 || row > 2 || col < 0 || col > 2) {
        throw new InvalidPositionException();
    }
    
    // Validate cell empty
    if (game.board.cells[row][col].symbol != Symbol.EMPTY) {
        throw new CellOccupiedException();
    }
    
    // Place symbol
    game.board.cells[row][col].symbol = game.currentPlayer.symbol;
    
    // Check win
    if (checkWin(game.board, game.currentPlayer.symbol)) {
        game.status = (game.currentPlayer.symbol == Symbol.X) ? 
                      GameStatus.X_WON : GameStatus.O_WON;
        return true;
    }
    
    // Check draw
    if (checkDraw(game.board)) {
        game.status = GameStatus.DRAW;
        return true;
    }
    
    // Switch turn
    game.currentPlayer = (game.currentPlayer == game.player1) ? 
                         game.player2 : game.player1;
    
    gameRepo.save(game);
    return false;  // Game continues
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE games (
    id VARCHAR(36) PRIMARY KEY,
    player1_id VARCHAR(36),
    player2_id VARCHAR(36),
    current_player_id VARCHAR(36),
    status ENUM('IN_PROGRESS', 'X_WON', 'O_WON', 'DRAW'),
    board_state VARCHAR(9),  -- "XXOO_X_O_" (9 chars)
    created_at TIMESTAMP
);

CREATE TABLE moves (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    game_id VARCHAR(36),
    player_id VARCHAR(36),
    row INT,
    col INT,
    symbol CHAR(1),
    move_number INT,
    timestamp TIMESTAMP
);

-- Get game
SELECT * FROM games WHERE id = ?;

-- Get move history
SELECT * FROM moves
WHERE game_id = ?
ORDER BY move_number;

-- Player stats
SELECT 
    COUNT(CASE WHEN status = 'X_WON' AND player1_id = ? THEN 1 END) +
    COUNT(CASE WHEN status = 'O_WON' AND player2_id = ? THEN 1 END) as wins,
    COUNT(*) as total_games
FROM games
WHERE player1_id = ? OR player2_id = ?;
```

---

## 5. Concurrency Handling

### Problem: Simultaneous Moves
**Solution: Optimistic Locking**
```java
class Game {
    @Version
    int version;
}

@Transactional
public boolean makeMove(String gameId, int row, int col) {
    Game game = gameRepo.findById(gameId);
    
    // Make move
    game.board.cells[row][col].symbol = game.currentPlayer.symbol;
    game.version++;
    
    gameRepo.save(game);  // Fails if version changed
    return true;
}
```

---

## 6. State & Validation Logic

### Game States
```
NULL → IN_PROGRESS (game created)
IN_PROGRESS → X_WON (X wins)
IN_PROGRESS → O_WON (O wins)
IN_PROGRESS → DRAW (board full)
```

### Validations
- Position: 0-2 for row and col
- Cell empty
- Player's turn
- Game in progress

### Edge Cases
- **First move**: Always X
- **Invalid position**: Reject
- **Cell occupied**: Reject
- **Game over**: No more moves

---

## 7. Improvements

1. **AI Opponent**: Minimax algorithm
2. **Undo Move**: Revert last move
3. **Larger Board**: 4x4, 5x5
4. **Online Multiplayer**: WebSocket
5. **Tournament Mode**: Bracket system
6. **Replay**: View game history

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Move logic: 12 min
- Win detection: 15 min
- Concurrency: 8 min
- Edge cases: 7 min
- Improvements: 5 min

### Key Points
- **2D array** for board
- **Win detection** (rows, cols, diagonals)
- **Turn management** (switch players)
- **Draw detection** (board full)
- **Simple state machine**

### Common Mistakes
- Not checking all win conditions
- Missing draw detection
- Allowing moves after game over
- Not validating turn
- Overcomplicating with AI

### Win Detection Optimization
```java
// Track counts per row/col/diagonal
int[] rowCounts = new int[3];
int[] colCounts = new int[3];
int diagCount1 = 0, diagCount2 = 0;

// On each move, update counts
// Win if any count == 3
```
