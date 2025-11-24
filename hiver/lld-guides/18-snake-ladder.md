# Design Snake and Ladder Game

**Role:** SDE-2 | **Year:** Apr 2024 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **2-4 players** take turns
- **Roll dice** (1-6)
- **Move token** based on dice
- **Snakes**: Move down
- **Ladders**: Move up
- **Win condition**: Reach position 100
- **Exact roll**: Must roll exact number to win

### Assumptions
- Board: 10x10 (100 cells)
- Standard snakes and ladders positions
- Single dice

---

## 2. Entities & Data Models

```java
class Game {
    String id;
    Board board;
    List<Player> players;
    int currentPlayerIndex;
    GameStatus status;
}

class Board {
    int size;  // 100
    Map<Integer, Integer> snakes;   // head -> tail
    Map<Integer, Integer> ladders;  // bottom -> top
}

class Player {
    String id;
    String name;
    int position;  // 0-100
    PlayerStatus status;  // PLAYING, WON
}

class Dice {
    int faces;  // 6
    
    public int roll() {
        return new Random().nextInt(faces) + 1;
    }
}

enum GameStatus { NOT_STARTED, IN_PROGRESS, FINISHED }
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface GameService {
    Game createGame(List<String> playerNames);
    int rollDice(String gameId);
    MoveResult makeMove(String gameId, int diceValue);
    GameStatus getStatus(String gameId);
}
```

### Flow: Game Play
1. Players take turns
2. Current player rolls dice
3. Calculate new position = current + dice
4. Check if exceeds 100
   - If yes: Stay at current (need exact roll)
5. Check for snake/ladder at new position
   - Snake: Move to tail
   - Ladder: Move to top
6. Update player position
7. Check win condition (position == 100)
8. Switch to next player

### Implementation
```java
public MoveResult makeMove(String gameId, int diceValue) {
    Game game = gameRepo.findById(gameId);
    Player currentPlayer = game.players.get(game.currentPlayerIndex);
    
    int newPosition = currentPlayer.position + diceValue;
    
    // Check if exceeds 100
    if (newPosition > 100) {
        return new MoveResult(currentPlayer.position, "Need exact roll");
    }
    
    // Check for snake or ladder
    if (game.board.snakes.containsKey(newPosition)) {
        newPosition = game.board.snakes.get(newPosition);
        System.out.println("Snake! Down to " + newPosition);
    } else if (game.board.ladders.containsKey(newPosition)) {
        newPosition = game.board.ladders.get(newPosition);
        System.out.println("Ladder! Up to " + newPosition);
    }
    
    currentPlayer.position = newPosition;
    
    // Check win
    if (newPosition == 100) {
        currentPlayer.status = PlayerStatus.WON;
        game.status = GameStatus.FINISHED;
        return new MoveResult(newPosition, currentPlayer.name + " wins!");
    }
    
    // Next player
    game.currentPlayerIndex = (game.currentPlayerIndex + 1) % game.players.size();
    
    return new MoveResult(newPosition, "Moved to " + newPosition);
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE games (
    id VARCHAR(36) PRIMARY KEY,
    status ENUM('NOT_STARTED', 'IN_PROGRESS', 'FINISHED'),
    current_player_index INT,
    created_at TIMESTAMP
);

CREATE TABLE players (
    id VARCHAR(36) PRIMARY KEY,
    game_id VARCHAR(36),
    name VARCHAR(100),
    position INT DEFAULT 0,
    status ENUM('PLAYING', 'WON'),
    player_order INT
);

CREATE TABLE game_moves (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    game_id VARCHAR(36),
    player_id VARCHAR(36),
    dice_value INT,
    from_position INT,
    to_position INT,
    move_type VARCHAR(20),  -- NORMAL, SNAKE, LADDER
    timestamp TIMESTAMP
);

-- Get game state
SELECT * FROM games WHERE id = ?;

-- Get players
SELECT * FROM players
WHERE game_id = ?
ORDER BY player_order;

-- Game history
SELECT * FROM game_moves
WHERE game_id = ?
ORDER BY timestamp;
```

---

## 5. Concurrency Handling

Not critical for single-device game, but for online:

**Solution: Turn-based Locking**
```java
@Transactional
public synchronized MoveResult makeMove(String gameId, String playerId) {
    Game game = gameRepo.findById(gameId);
    
    // Validate it's player's turn
    Player currentPlayer = game.players.get(game.currentPlayerIndex);
    if (!currentPlayer.id.equals(playerId)) {
        throw new NotYourTurnException();
    }
    
    // Make move
    // ...
}
```

---

## 6. State & Validation Logic

### Game States
```
NOT_STARTED → IN_PROGRESS (game starts)
IN_PROGRESS → FINISHED (player wins)
```

### Validations
- 2-4 players
- Dice: 1-6
- Position: 0-100
- Player's turn

### Edge Cases
- Roll 6 at position 96: Stay at 96 (need exact)
- Multiple snakes/ladders in sequence: Apply only first
- Last player wins: Game ends

---

## 7. Improvements

1. **Multiple Dice**: Roll 2 dice
2. **Special Rules**: Roll 6 → Extra turn
3. **Power-ups**: Skip turn, block opponent
4. **Multiplayer Online**: WebSocket for real-time
5. **Leaderboard**: Track wins
6. **Custom Boards**: User-defined snakes/ladders

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Game logic: 20 min
- Edge cases: 10 min
- Extensions: 10 min
- Code: 7 min

### Key Points
- **Turn-based** game loop
- **Snake/Ladder** lookup (HashMap)
- **Exact roll** to win
- **Simple state machine**

### Common Mistakes
- Not handling exact roll requirement
- Missing snake/ladder check
- Forgetting to switch turns
- Overcomplicating with graphics
