# Design Task Scheduler (Cron-like)

**Role:** SDE-2 | **Year:** Aug 2024 | **Source:** LeetCode Discuss

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Schedule tasks** with cron expressions
- **One-time** and **recurring** tasks
- **Task execution** at specified time
- **Retry** on failure
- **Task dependencies** (Task B after Task A)
- **Priority** levels

### Non-Functional Requirements
- Accurate scheduling (±1 second)
- Handle 10K+ tasks
- Distributed execution
- Fault-tolerant

### Assumptions
- Cron format: `* * * * *` (min hour day month weekday)
- Max retry: 3 attempts
- Task timeout: 5 minutes

---

## 2. Entities & Data Models

```java
class Task {
    String id;
    String name;
    String cronExpression;  // "0 9 * * *" = 9 AM daily
    TaskType type;          // ONE_TIME, RECURRING
    TaskStatus status;
    String executorClass;   // Fully qualified class name
    Map<String, String> params;
    int priority;
    int retryCount;
    LocalDateTime nextRunTime;
    LocalDateTime lastRunTime;
}

enum TaskType { ONE_TIME, RECURRING }
enum TaskStatus { SCHEDULED, RUNNING, COMPLETED, FAILED, CANCELLED }

interface TaskExecutor {
    void execute(Map<String, String> params);
}

class TaskExecution {
    String id;
    String taskId;
    LocalDateTime startTime;
    LocalDateTime endTime;
    ExecutionStatus status;
    String errorMessage;
}

class TaskDependency {
    String taskId;
    String dependsOnTaskId;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface SchedulerService {
    String scheduleTask(String name, String cronExpr, String executorClass, Map<String, String> params);
    boolean cancelTask(String taskId);
    TaskExecution getExecutionStatus(String taskId);
    List<Task> getUpcomingTasks(int limit);
}
```

### Flow: Schedule Task
1. Parse cron expression
2. Calculate next run time
3. Store task in database
4. Add to priority queue (sorted by nextRunTime)

### Flow: Execute Tasks (Main Loop)
```java
public void run() {
    while (true) {
        // Get tasks due for execution
        List<Task> dueTasks = getDueTasks();
        
        for (Task task : dueTasks) {
            executor.submit(() -> executeTask(task));
        }
        
        Thread.sleep(1000);  // Check every second
    }
}

private void executeTask(Task task) {
    try {
        task.status = RUNNING;
        updateTask(task);
        
        // Instantiate executor
        TaskExecutor executor = (TaskExecutor) Class.forName(task.executorClass).newInstance();
        executor.execute(task.params);
        
        task.status = COMPLETED;
        task.lastRunTime = LocalDateTime.now();
        
        // Calculate next run for recurring
        if (task.type == RECURRING) {
            task.nextRunTime = calculateNextRun(task.cronExpression);
        }
    } catch (Exception e) {
        handleFailure(task, e);
    }
}

private void handleFailure(Task task, Exception e) {
    task.retryCount++;
    
    if (task.retryCount < MAX_RETRIES) {
        task.nextRunTime = LocalDateTime.now().plusMinutes(5);  // Retry in 5 min
        task.status = SCHEDULED;
    } else {
        task.status = FAILED;
    }
    updateTask(task);
}
```

### Cron Expression Parsing
```java
public LocalDateTime calculateNextRun(String cronExpr) {
    // Parse: "0 9 * * *" = minute=0, hour=9, day=*, month=*, weekday=*
    String[] parts = cronExpr.split(" ");
    int minute = Integer.parseInt(parts[0]);
    int hour = Integer.parseInt(parts[1]);
    
    LocalDateTime next = LocalDateTime.now();
    next = next.withMinute(minute).withHour(hour).withSecond(0);
    
    if (next.isBefore(LocalDateTime.now())) {
        next = next.plusDays(1);  // Next day
    }
    
    return next;
}
```

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE tasks (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255),
    cron_expression VARCHAR(100),
    type ENUM('ONE_TIME', 'RECURRING'),
    status ENUM('SCHEDULED', 'RUNNING', 'COMPLETED', 'FAILED', 'CANCELLED'),
    executor_class VARCHAR(500),
    params JSON,
    priority INT DEFAULT 0,
    retry_count INT DEFAULT 0,
    next_run_time TIMESTAMP,
    last_run_time TIMESTAMP,
    INDEX idx_next_run (status, next_run_time, priority)
);

CREATE TABLE task_executions (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    status ENUM('SUCCESS', 'FAILED'),
    error_message TEXT,
    INDEX idx_task (task_id, start_time)
);

-- Get due tasks
SELECT * FROM tasks
WHERE status = 'SCHEDULED'
  AND next_run_time <= NOW()
ORDER BY priority DESC, next_run_time
LIMIT 100
FOR UPDATE SKIP LOCKED;

-- Task execution history
SELECT * FROM task_executions
WHERE task_id = ?
ORDER BY start_time DESC
LIMIT 10;

-- Failed tasks
SELECT * FROM tasks
WHERE status = 'FAILED' AND retry_count < 3;
```

---

## 5. Concurrency Handling

### Problem: Multiple Schedulers Pick Same Task
**Solution: Database Lock**
```sql
SELECT * FROM tasks
WHERE status = 'SCHEDULED' AND next_run_time <= NOW()
FOR UPDATE SKIP LOCKED;
```

### Problem: Long-running Task Blocks Others
**Solution: Thread Pool**
```java
private ExecutorService executor = Executors.newFixedThreadPool(10);

public void run() {
    while (true) {
        List<Task> tasks = getDueTasks();
        for (Task task : tasks) {
            executor.submit(() -> executeTask(task));
        }
    }
}
```

### Problem: Distributed Scheduling
**Solution: Leader Election (Zookeeper/Redis)**
```java
if (isLeader()) {
    scheduleTasks();
} else {
    waitForLeaderFailover();
}
```

---

## 6. State & Validation Logic

### Task States
```
NULL → SCHEDULED (task created)
SCHEDULED → RUNNING (execution starts)
RUNNING → COMPLETED (success)
RUNNING → FAILED (error, retry if count < 3)
FAILED → SCHEDULED (retry)
* → CANCELLED (user cancels)
```

### Validations
- Cron expression valid
- Executor class exists
- Next run time in future
- Priority: 0-10

### Edge Cases
- **Task timeout**: Kill after 5 minutes
- **Missed execution**: Run immediately or skip
- **Daylight saving**: Adjust cron calculation
- **Leap seconds**: Ignore (rare)

---

## 7. Improvements

1. **Task Dependencies**: DAG execution
2. **Distributed Execution**: Partition tasks by hash
3. **Monitoring**: Alert on failures
4. **Rate Limiting**: Max concurrent tasks
5. **Webhook Notifications**: On completion
6. **UI Dashboard**: View/manage tasks

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 7 min
- Scheduling logic: 15 min
- Execution: 10 min
- Concurrency: 10 min
- SQL: 8 min
- Improvements: 5 min

### Key Points
- **Priority queue** for tasks
- **Cron parsing** for next run
- **Thread pool** for execution
- **Retry with backoff**
- **SKIP LOCKED** for distributed

### Common Mistakes
- Not handling concurrent execution
- Missing retry logic
- Synchronous execution (blocks)
- No timeout handling
