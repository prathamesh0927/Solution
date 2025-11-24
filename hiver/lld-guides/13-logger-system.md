# Design Logger System (with levels, sinks)

**Role:** SDE-2 | **Year:** Sep 2024 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Log levels**: DEBUG, INFO, WARN, ERROR, FATAL
- **Multiple sinks**: Console, File, Database, Remote
- **Filtering**: By level, component, timestamp
- **Formatting**: Configurable log format
- **Async logging**: Non-blocking
- **Log rotation**: File size/time-based

### Non-Functional Requirements
- Low latency (<1ms overhead)
- Handle 10K logs/sec
- Thread-safe
- Minimal memory footprint

### Assumptions
- Default level: INFO
- File rotation: 10MB or daily
- Buffer size: 1000 logs

---

## 2. Entities & Data Models

```java
enum LogLevel {
    DEBUG(0), INFO(1), WARN(2), ERROR(3), FATAL(4);
    int priority;
}

class LogMessage {
    LogLevel level;
    String message;
    String component;  // "UserService", "PaymentService"
    LocalDateTime timestamp;
    String threadName;
    Map<String, String> context;  // MDC (Mapped Diagnostic Context)
}

interface LogSink {
    void write(LogMessage message);
    void flush();
    void close();
}

class ConsoleSink implements LogSink {
    public void write(LogMessage msg) {
        System.out.println(format(msg));
    }
}

class FileSink implements LogSink {
    String filePath;
    BufferedWriter writer;
    long maxFileSize;
    
    public void write(LogMessage msg) {
        if (shouldRotate()) rotate();
        writer.write(format(msg));
    }
}

class Logger {
    String name;
    LogLevel minLevel;
    List<LogSink> sinks;
    LogFormatter formatter;
    BlockingQueue<LogMessage> buffer;  // For async
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface LoggerService {
    Logger getLogger(String name);
    void debug(String message);
    void info(String message);
    void warn(String message);
    void error(String message, Throwable ex);
    void fatal(String message);
}

interface LoggerConfig {
    void setLevel(LogLevel level);
    void addSink(LogSink sink);
    void setFormatter(LogFormatter formatter);
}
```

### Flow: Log Message
1. Check if level enabled (e.g., DEBUG disabled in prod)
2. Create LogMessage with metadata
3. **Async**: Add to buffer queue
4. Background thread processes queue
5. Apply filters
6. Format message
7. Write to all sinks
8. Flush if needed

### Flow: Async Logging
```java
class AsyncLogger {
    private BlockingQueue<LogMessage> queue = new ArrayBlockingQueue<>(1000);
    private ExecutorService executor = Executors.newSingleThreadExecutor();
    
    public void log(LogLevel level, String message) {
        if (level.priority < minLevel.priority) return;
        
        LogMessage msg = new LogMessage(level, message, LocalDateTime.now());
        queue.offer(msg);  // Non-blocking
    }
    
    private void processQueue() {
        executor.submit(() -> {
            while (true) {
                LogMessage msg = queue.take();
                for (LogSink sink : sinks) {
                    sink.write(msg);
                }
            }
        });
    }
}
```

### Flow: File Rotation
```java
public void rotate() {
    writer.close();
    
    // Rename current file
    String timestamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss"));
    File current = new File(filePath);
    File archived = new File(filePath + "." + timestamp);
    current.renameTo(archived);
    
    // Create new file
    writer = new BufferedWriter(new FileWriter(filePath));
    
    // Cleanup old files (keep last 7 days)
    cleanupOldLogs();
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    level ENUM('DEBUG', 'INFO', 'WARN', 'ERROR', 'FATAL'),
    message TEXT,
    component VARCHAR(100),
    timestamp TIMESTAMP,
    thread_name VARCHAR(100),
    context JSON,
    INDEX idx_level_time (level, timestamp),
    INDEX idx_component (component, timestamp)
);

-- Get errors in last hour
SELECT * FROM logs
WHERE level IN ('ERROR', 'FATAL')
  AND timestamp > NOW() - INTERVAL 1 HOUR
ORDER BY timestamp DESC;

-- Error count by component
SELECT component, COUNT(*) as error_count
FROM logs
WHERE level = 'ERROR' AND timestamp > NOW() - INTERVAL 1 DAY
GROUP BY component
ORDER BY error_count DESC;

-- Cleanup old logs
DELETE FROM logs WHERE timestamp < NOW() - INTERVAL 30 DAY;
```

---

## 5. Concurrency Handling

### Problem: Concurrent Writes to File
**Solution: Single Writer Thread**
```java
private final BlockingQueue<LogMessage> queue = new LinkedBlockingQueue<>();
private final Thread writerThread = new Thread(() -> {
    while (true) {
        LogMessage msg = queue.take();
        fileWriter.write(format(msg));
    }
});
```

### Problem: Buffer Overflow
**Solution: Bounded Queue with Policy**
```java
// Drop oldest
if (!queue.offer(msg)) {
    queue.poll();  // Remove oldest
    queue.offer(msg);
}

// Or block (not recommended for logging)
queue.put(msg);
```

---

## 6. State & Validation Logic

### Validations
- Level: Must be valid enum
- Message: Not null
- Sink: Must be initialized

### Edge Cases
- **Disk full**: Switch to console, alert
- **Queue full**: Drop or block
- **Sink failure**: Continue with other sinks
- **Circular logging**: Logger logs itself (prevent)
- **Shutdown**: Flush all buffers

---

## 7. Improvements

1. **Structured Logging**: JSON format
2. **Log Aggregation**: Ship to ELK/Splunk
3. **Sampling**: Log 1% of DEBUG in prod
4. **Correlation ID**: Track requests across services
5. **Performance Metrics**: Log processing time
6. **Compression**: Gzip archived logs

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- Async design: 12 min
- Sinks: 10 min
- Concurrency: 10 min
- Rotation: 8 min
- Improvements: 7 min

### Key Points
- **Async logging** (non-blocking)
- **Multiple sinks** (Strategy pattern)
- **File rotation** (size/time-based)
- **Thread-safe queue**
- **Level filtering**

### Common Mistakes
- Synchronous logging (blocks application)
- Not handling disk full
- Missing thread safety
- No buffer overflow handling
