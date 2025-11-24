# Design Notification Service (Push/Email/SMS)

**Role:** SDE-2 | **Year:** Jan 2025 | **Source:** LeetCode Discuss

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Send notifications** via Push, Email, SMS
- **Template support** with variables
- **Scheduling** for future delivery
- **Retry logic** for failures
- **User preferences** (opt-in/opt-out)
- **Delivery tracking** (sent, delivered, read)

### Non-Functional Requirements
- Handle 1M notifications/day
- Delivery within 5 seconds
- 99% delivery rate
- Support multiple providers

### Assumptions
- Third-party providers: FCM (Push), SendGrid (Email), Twilio (SMS)
- Max retry: 3 attempts
- Priority levels: HIGH, MEDIUM, LOW

---

## 2. Entities & Data Models

```java
class Notification {
    String id;
    String userId;
    NotificationType type;  // PUSH, EMAIL, SMS
    NotificationPriority priority;
    String templateId;
    Map<String, String> variables;
    NotificationStatus status;
    LocalDateTime scheduledAt;
    LocalDateTime sentAt;
    int retryCount;
}

enum NotificationType { PUSH, EMAIL, SMS }
enum NotificationPriority { HIGH, MEDIUM, LOW }
enum NotificationStatus { PENDING, SENT, DELIVERED, FAILED, CANCELLED }

class NotificationTemplate {
    String id;
    String name;
    NotificationType type;
    String subject;  // For email
    String body;
    List<String> variables;  // ["userName", "amount"]
}

class UserPreference {
    String userId;
    boolean emailEnabled;
    boolean pushEnabled;
    boolean smsEnabled;
    Set<String> mutedCategories;
}

class DeliveryLog {
    String notificationId;
    String provider;  // "FCM", "SendGrid"
    String providerMessageId;
    NotificationStatus status;
    String errorMessage;
    LocalDateTime timestamp;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface NotificationService {
    String sendNotification(String userId, String templateId, Map<String, String> vars);
    String scheduleNotification(String userId, String templateId, LocalDateTime time);
    boolean cancelNotification(String notificationId);
    DeliveryStatus getStatus(String notificationId);
}

interface TemplateService {
    NotificationTemplate createTemplate(String name, NotificationType type, String body);
    String renderTemplate(String templateId, Map<String, String> variables);
}
```

### Flow: Send Notification
1. Validate user preferences (check opt-out)
2. Load template
3. Render with variables: "Hello {{userName}}" → "Hello John"
4. Create Notification entity (status=PENDING)
5. **Enqueue** to message queue (Kafka/RabbitMQ)
6. Return notification ID

### Flow: Process Queue (Worker)
1. Dequeue notification
2. Select provider based on type
3. **Send via provider**:
   - Push: FCM API
   - Email: SendGrid API
   - SMS: Twilio API
4. Update status (SENT/FAILED)
5. Log delivery
6. If failed: Retry with exponential backoff

### Flow: Scheduled Notifications
1. Cron job scans pending notifications
2. Find notifications where scheduledAt <= now
3. Enqueue for processing
4. Mark as queued

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE notifications (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),
    type ENUM('PUSH', 'EMAIL', 'SMS'),
    priority ENUM('HIGH', 'MEDIUM', 'LOW'),
    template_id VARCHAR(36),
    status ENUM('PENDING', 'SENT', 'DELIVERED', 'FAILED'),
    scheduled_at TIMESTAMP,
    sent_at TIMESTAMP,
    retry_count INT DEFAULT 0,
    INDEX idx_user (user_id),
    INDEX idx_status_scheduled (status, scheduled_at)
);

CREATE TABLE user_preferences (
    user_id VARCHAR(36) PRIMARY KEY,
    email_enabled BOOLEAN DEFAULT TRUE,
    push_enabled BOOLEAN DEFAULT TRUE,
    sms_enabled BOOLEAN DEFAULT FALSE
);

CREATE TABLE delivery_logs (
    notification_id VARCHAR(36),
    provider VARCHAR(50),
    status VARCHAR(20),
    error_message TEXT,
    timestamp TIMESTAMP,
    INDEX idx_notification (notification_id)
);

-- Get pending scheduled notifications
SELECT * FROM notifications
WHERE status = 'PENDING' AND scheduled_at <= NOW()
ORDER BY priority DESC, scheduled_at
LIMIT 100;

-- Delivery rate by type
SELECT type, 
       COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END) * 100.0 / COUNT(*) as delivery_rate
FROM notifications
WHERE sent_at > NOW() - INTERVAL 1 DAY
GROUP BY type;

-- Failed notifications for retry
SELECT * FROM notifications
WHERE status = 'FAILED' AND retry_count < 3
ORDER BY priority DESC;
```

---

## 5. Concurrency Handling

### Problem: Duplicate Sends
**Scenario**: Worker crashes, notification reprocessed

**Solution: Idempotency Key**
```java
class Notification {
    String idempotencyKey;  // Client-generated UUID
}

public void sendNotification(Notification notif) {
    // Check if already processed
    if (deliveryLogRepo.existsByIdempotencyKey(notif.idempotencyKey)) {
        return;  // Skip
    }
    
    // Send
    providerService.send(notif);
    
    // Log with idempotency key
    deliveryLogRepo.save(new DeliveryLog(notif.idempotencyKey, ...));
}
```

### Problem: Queue Ordering
**Scenario**: HIGH priority sent after LOW

**Solution: Priority Queue**
```java
// Kafka: Use priority partitions
// RabbitMQ: Priority queue
queue.publish(notification, priority=notification.priority);
```

---

## 6. State & Validation Logic

### State Machine
```
PENDING → SENT (provider accepts)
SENT → DELIVERED (provider confirms)
SENT → FAILED (provider error)
FAILED → SENT (retry)
```

### Validations
- User has channel enabled
- Template exists
- Variables match template
- Scheduled time in future

### Edge Cases
- User opts out mid-flight: Cancel
- Provider rate limit: Backoff
- Invalid email/phone: Mark FAILED, don't retry
- Template missing variable: Use default

---

## 7. Improvements

1. **Batching**: Send 100 emails in one API call
2. **Fallback Providers**: SendGrid → AWS SES
3. **A/B Testing**: Test subject lines
4. **Analytics**: Open rate, click rate
5. **Rate Limiting**: Per-user send limits
6. **Dead Letter Queue**: Manual review of failures

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 7 min
- APIs + Flows: 12 min
- Queue design: 10 min
- Concurrency: 10 min
- SQL: 8 min
- Improvements: 8 min

### Key Points
- **Message queue** for async processing
- **Idempotency** for retries
- **User preferences** before sending
- **Exponential backoff** for retries
- **Provider abstraction** for flexibility

### Common Mistakes
- Sending synchronously (slow)
- No retry logic
- Ignoring user preferences
- Not tracking delivery status
