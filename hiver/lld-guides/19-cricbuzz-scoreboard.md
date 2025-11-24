# Design Cricbuzz Scoreboard

**Role:** SDE-2 | **Year:** Mar 2024 | **Source:** LeetCode Discuss

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Live score** updates (runs, wickets, overs)
- **Ball-by-ball** commentary
- **Player statistics** (runs, balls, strike rate)
- **Team score** and run rate
- **Match status** (live, upcoming, completed)
- **Partnerships** and fall of wickets

### Non-Functional Requirements
- Real-time updates (<1 second)
- Support 1000+ concurrent matches
- Historical data storage

### Assumptions
- T20/ODI/Test formats
- Standard cricket rules
- Focus on batting/bowling stats

---

## 2. Entities & Data Models

```java
class Match {
    String id;
    Team team1;
    Team team2;
    MatchType type;  // T20, ODI, TEST
    MatchStatus status;
    String venue;
    LocalDateTime startTime;
    Team battingTeam;
    Team bowlingTeam;
    int currentInnings;
}

class Team {
    String id;
    String name;
    List<Player> players;
    int score;
    int wickets;
    double overs;
}

class Player {
    String id;
    String name;
    PlayerRole role;  // BATSMAN, BOWLER, ALL_ROUNDER
}

class Innings {
    String matchId;
    int inningsNumber;
    Team battingTeam;
    int totalRuns;
    int wickets;
    double overs;
    List<Ball> balls;
}

class Ball {
    int ballNumber;
    Player batsman;
    Player bowler;
    int runs;
    boolean isWicket;
    WicketType wicketType;  // BOWLED, CAUGHT, LBW, RUN_OUT
    boolean isExtra;
    ExtraType extraType;    // WIDE, NO_BALL, BYE, LEG_BYE
    String commentary;
}

class BattingStats {
    Player player;
    int runs;
    int balls;
    int fours;
    int sixes;
    double strikeRate;
}

class BowlingStats {
    Player player;
    double overs;
    int runs;
    int wickets;
    double economy;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ScorecardService {
    Match getMatch(String matchId);
    void updateScore(String matchId, BallUpdate update);
    Innings getInnings(String matchId, int inningsNumber);
    BattingStats getBattingStats(String matchId, String playerId);
    BowlingStats getBowlingStats(String matchId, String playerId);
}
```

### Flow: Update Score (Ball-by-Ball)
1. Scorer enters ball details
2. Update runs scored
3. Check for extras (wide, no-ball)
4. Check for wicket
5. Update batsman stats
6. Update bowler stats
7. Update team score
8. Increment ball count
9. Check over complete (6 legal balls)
10. Broadcast update to clients

### Implementation
```java
public void updateScore(String matchId, BallUpdate update) {
    Match match = matchRepo.findById(matchId);
    Innings innings = getCurrentInnings(match);
    
    int runsScored = update.runs;
    
    // Handle extras
    if (update.isWide || update.isNoBall) {
        runsScored += 1;  // Extra run
        // Don't increment ball count for wide
    }
    
    // Update team score
    innings.totalRuns += runsScored;
    
    // Update batsman stats
    BattingStats batsman = getBattingStats(innings, update.batsmanId);
    batsman.runs += update.runs;
    batsman.balls += (update.isWide ? 0 : 1);
    if (update.runs == 4) batsman.fours++;
    if (update.runs == 6) batsman.sixes++;
    batsman.strikeRate = (batsman.runs * 100.0) / batsman.balls;
    
    // Update bowler stats
    BowlingStats bowler = getBowlingStats(innings, update.bowlerId);
    bowler.runs += runsScored;
    if (!update.isWide && !update.isNoBall) {
        bowler.overs += 0.1;  // Increment ball count
        if (bowler.overs % 1.0 == 0.6) {
            bowler.overs = Math.floor(bowler.overs) + 1.0;  // Complete over
        }
    }
    bowler.economy = bowler.runs / bowler.overs;
    
    // Handle wicket
    if (update.isWicket) {
        innings.wickets++;
        bowler.wickets++;
        
        // Check innings end
        if (innings.wickets == 10) {
            endInnings(match);
        }
    }
    
    // Save ball
    Ball ball = new Ball(update);
    innings.balls.add(ball);
    
    // Broadcast update
    broadcastUpdate(match);
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE matches (
    id VARCHAR(36) PRIMARY KEY,
    team1_id VARCHAR(36),
    team2_id VARCHAR(36),
    match_type ENUM('T20', 'ODI', 'TEST'),
    status ENUM('UPCOMING', 'LIVE', 'COMPLETED'),
    venue VARCHAR(255),
    start_time TIMESTAMP
);

CREATE TABLE innings (
    id VARCHAR(36) PRIMARY KEY,
    match_id VARCHAR(36),
    innings_number INT,
    batting_team_id VARCHAR(36),
    total_runs INT,
    wickets INT,
    overs DECIMAL(4,1)
);

CREATE TABLE balls (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    innings_id VARCHAR(36),
    ball_number INT,
    batsman_id VARCHAR(36),
    bowler_id VARCHAR(36),
    runs INT,
    is_wicket BOOLEAN,
    wicket_type VARCHAR(20),
    is_extra BOOLEAN,
    extra_type VARCHAR(20),
    commentary TEXT,
    INDEX idx_innings (innings_id, ball_number)
);

CREATE TABLE batting_stats (
    match_id VARCHAR(36),
    player_id VARCHAR(36),
    runs INT,
    balls INT,
    fours INT,
    sixes INT,
    strike_rate DECIMAL(5,2),
    PRIMARY KEY (match_id, player_id)
);

-- Get live matches
SELECT * FROM matches
WHERE status = 'LIVE'
ORDER BY start_time;

-- Get innings summary
SELECT * FROM innings
WHERE match_id = ?
ORDER BY innings_number;

-- Top scorers in match
SELECT p.name, bs.runs, bs.balls, bs.strike_rate
FROM batting_stats bs
JOIN players p ON bs.player_id = p.id
WHERE bs.match_id = ?
ORDER BY bs.runs DESC;

-- Ball-by-ball commentary
SELECT b.ball_number, p1.name as batsman, p2.name as bowler, 
       b.runs, b.is_wicket, b.commentary
FROM balls b
JOIN players p1 ON b.batsman_id = p1.id
JOIN players p2 ON b.bowler_id = p2.id
WHERE b.innings_id = ?
ORDER BY b.ball_number;
```

---

## 5. Concurrency Handling

### Problem: Simultaneous Score Updates
**Solution: Sequential Processing**
```java
private final BlockingQueue<BallUpdate> updateQueue = new LinkedBlockingQueue<>();

public void updateScore(BallUpdate update) {
    updateQueue.offer(update);
}

// Single thread processes updates
private void processUpdates() {
    while (true) {
        BallUpdate update = updateQueue.take();
        processUpdate(update);
    }
}
```

---

## 6. State & Validation Logic

### Match States
```
UPCOMING → LIVE (match starts)
LIVE → COMPLETED (match ends)
LIVE → ABANDONED (rain, etc.)
```

### Validations
- Runs: 0-6 (or extras)
- Wickets: 0-10 per innings
- Overs: Valid format (5.5 → 6.0)
- Ball count: 6 per over

### Edge Cases
- **No-ball**: Extra run, re-bowl
- **Wide**: Extra run, re-bowl
- **Run out**: Wicket, no bowler credit
- **Retired hurt**: Batsman can return
- **Over complete**: Switch bowler

---

## 7. Improvements

1. **Wagon Wheel**: Shot visualization
2. **Manhattan Graph**: Over-by-over runs
3. **Win Probability**: ML-based prediction
4. **Video Highlights**: Link to clips
5. **Push Notifications**: Wickets, milestones
6. **Fantasy Points**: Calculate player points

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 10 min
- Score update logic: 15 min
- Stats calculation: 10 min
- SQL: 10 min
- Edge cases: 10 min

### Key Points
- **Ball-by-ball** granularity
- **Stats calculation** (strike rate, economy)
- **Extras handling** (wide, no-ball)
- **Real-time updates** (WebSocket)
- **Innings management**

### Common Mistakes
- Not handling extras correctly
- Missing over completion logic (5.5 → 6.0)
- Forgetting wicket types (run out ≠ bowler wicket)
- Not calculating derived stats (strike rate, economy)
