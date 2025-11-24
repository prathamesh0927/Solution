# Chess Game - LLD Interview Guide

## Quick Overview (30 seconds)
A chess game implementation demonstrating **Strategy Pattern** for piece movements and **Factory Pattern** for piece creation. Clean separation of concerns with ~285 lines of code.

## Architecture (1-2 minutes)

### Core Components
1. **Position** - Value object for board coordinates
2. **Piece** (abstract) - Base class with color, type, and move strategy
3. **MoveStrategy** (interface) - Defines piece movement behavior
4. **Board** - 8x8 grid management
5. **ChessGame** - Game controller with turn management

## Design Patterns Explained

### 1. Strategy Pattern ⭐
**Why?** Each chess piece moves differently (Rook moves linearly, Knight moves in L-shape, etc.)

**Implementation:**
```java
interface MoveStrategy {
    List<Position> getValidMoves(Position from, Board board, Color color);
}
```

**Concrete Strategies:**
- `LinearMoveStrategy` - For Rook, Bishop, Queen (configurable directions)
- `KnightMoveStrategy` - L-shaped movement
- Lambda for Pawn - Simple forward/diagonal capture logic

**Benefits:**
- Easy to add new pieces without modifying existing code (Open/Closed Principle)
- Each strategy is independently testable
- Piece class delegates movement logic to strategy

### 2. Factory Pattern ⭐
**Why?** Creating pieces with correct strategies is complex

**Implementation:**
```java
class PieceFactory {
    public static Piece createPiece(PieceType type, Color color) {
        // Returns piece with appropriate strategy
    }
}
```

**Benefits:**
- Centralized piece creation logic
- Hides complexity of strategy assignment
- Easy to modify piece configurations

## Key Interview Talking Points

### SOLID Principles Demonstrated
1. **Single Responsibility**: Each class has one job
   - `Board` manages grid
   - `ChessGame` manages game flow
   - `MoveStrategy` handles movement logic

2. **Open/Closed**: Can add new piece types without modifying existing code
   - Just create new `MoveStrategy` implementation

3. **Liskov Substitution**: All strategies are interchangeable
   - Any `MoveStrategy` can be used with any `Piece`

4. **Interface Segregation**: Small, focused interfaces
   - `MoveStrategy` has single method

5. **Dependency Inversion**: `Piece` depends on `MoveStrategy` abstraction, not concrete implementations

### Extensibility Examples
**Interviewer: "How would you add castling?"**
- Create `CastlingMoveStrategy` that checks king/rook haven't moved
- Modify King's strategy to composite with castling strategy

**Interviewer: "How would you add en passant?"**
- Add move history to `Board` or `ChessGame`
- Modify `PawnMoveStrategy` to check last move

**Interviewer: "How would you add check/checkmate detection?"**
- Add `isInCheck(Color)` method to `ChessGame`
- Simulate all opponent moves to see if king can be captured
- Filter valid moves that don't leave king in check

**Interviewer: "How would you make this multiplayer?"**
- Extract `Player` class with color and connection info
- Add `GameSession` to manage player turns and communication
- Use Observer pattern for move notifications

## Code Walkthrough Flow

1. **Start with enums** - Simple data types
2. **Show Position** - Value object with equals/hashCode
3. **Explain Strategy Pattern** - Interface + implementations
4. **Show Piece abstraction** - Delegates to strategy
5. **Explain Factory** - Simplifies piece creation
6. **Show Board** - Simple grid management
7. **Show ChessGame** - Orchestrates everything

## Time Complexity
- `makeMove()`: O(N) where N = number of valid moves for piece (typically < 30)
- `getValidMoves()`: O(N) where N = board size (64 for chess)

## Space Complexity
- O(1) for board (fixed 8x8 grid)
- O(N) for storing valid moves temporarily

## What to Emphasize
✅ **Design patterns** - Strategy and Factory clearly demonstrated  
✅ **Clean code** - Well-organized, readable, documented  
✅ **Extensibility** - Easy to add features  
✅ **SOLID principles** - Multiple principles demonstrated  
✅ **Simplicity** - Not over-engineered, interview-appropriate  

## What NOT to Worry About
❌ Complete chess rules (castling, en passant, promotion)  
❌ Check/checkmate detection  
❌ Move history/undo  
❌ AI opponent  
❌ Persistence/serialization  

**Remember:** In LLD interviews, focus on demonstrating design principles and patterns, not implementing every feature!
