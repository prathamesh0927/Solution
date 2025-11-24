# Design WhatsApp Chat (1:1 + Group)

**Role:** SDE-2 | **Year:** Mar 2025 | **Source:** AmbitionBox

---

## 1. Requirements + Assumptions

### Functional Requirements
- **1:1 Chat**: Send/receive text messages
- **Group Chat**: Create groups, add/remove members
- **Message Status**: Sent, Delivered, Read
- **Media Sharing**: Images, videos, documents
- **Online Status**: Show user online/offline
- **Typing Indicator**: Show when user typing
- **Message History**: Retrieve past messages

### Non-Functional Requirements
- Real-time delivery (<1 second)
- Support 1M+ concurrent users
- 99.9% availability
- End-to-end encryption (mention, not implement)

### Assumptions
- Max group size: 256 members
- Message retention: Indefinite
- Max message size: 4KB text, 16MB media
- Users identified by phone number

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String phoneNumber;
    String name;
    String profilePicUrl;
    UserStatus status;        // ONLINE, OFFLINE, AWAY
    LocalDateTime lastSeen;
}

class Chat {
    String id;
    ChatType type;            // ONE_TO_ONE, GROUP
    List<String> participantIds;
    LocalDateTime createdAt;
    LocalDateTime lastMessageAt;
}

class GroupChat extends Chat {
    String name;
    String groupIconUrl;
    String adminId;
    List<String> adminIds;    // Multiple admins
}

class Message {
    String id;
    String chatId;
    String senderId;
    String content;
    MessageType type;         // TEXT, IMAGE, VIDEO, DOCUMENT
    String mediaUrl;
    LocalDateTime sentAt;
    LocalDateTime deliveredAt;
    LocalDateTime readAt;
    String replyToMessageId;  // For replies
}

class MessageStatus {
    String messageId;
    String userId;
    MessageStatusType status; // SENT, DELIVERED, READ
    LocalDateTime timestamp;
}

class ChatParticipant {
    String chatId;
    String userId;
    LocalDateTime joinedAt;
    LocalDateTime leftAt;
    boolean isAdmin;
    boolean isMuted;
}
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface ChatService {
    Chat createOneToOneChat(String user1Id, String user2Id);
    Chat createGroupChat(String creatorId, String name, List<String> memberIds);
    Message sendMessage(String senderId, String chatId, String content, MessageType type);
    List<Message> getMessages(String chatId, int limit, String beforeMessageId);
    void markAsDelivered(String messageId, String userId);
    void markAsRead(String messageId, String userId);
}

interface GroupService {
    void addMember(String chatId, String adminId, String newMemberId);
    void removeMember(String chatId, String adminId, String memberId);
    void makeAdmin(String chatId, String adminId, String memberId);
    void leaveGroup(String chatId, String userId);
}

interface PresenceService {
    void updateStatus(String userId, UserStatus status);
    UserStatus getStatus(String userId);
    void sendTypingIndicator(String userId, String chatId);
}
```

### Flow: Send Message (1:1)
1. User A types message
2. Client sends to server via WebSocket
3. Server validates sender in chat
4. **Store message** in database
5. **Update chat** lastMessageAt
6. **Deliver to User B**:
   - If online: Push via WebSocket
   - If offline: Queue for later delivery
7. **Send acknowledgment** to User A (SENT)
8. User B receives → Mark DELIVERED
9. User B reads → Mark READ
10. Update User A's UI with status

### Flow: Send Message (Group)
1. User A sends message to group
2. Server stores message
3. **Fan-out to all members**:
   - For each member (except sender):
     - If online: Push via WebSocket
     - If offline: Queue notification
4. Each member receives → Mark DELIVERED for that user
5. Each member reads → Mark READ for that user
6. User A sees "Read by 5/10 members"

### Flow: Create Group
1. User A creates group with name
2. User A selects members (B, C, D)
3. Server creates Chat entity (type=GROUP)
4. Add all participants to ChatParticipant table
5. Set User A as admin
6. Send "Group created" system message
7. Notify all members

### Flow: Online/Offline Status
1. User opens app → WebSocket connection
2. Server marks user ONLINE
3. Broadcast to user's contacts
4. User closes app → Connection drops
5. Server marks user OFFLINE (after timeout)
6. Update lastSeen timestamp
7. Broadcast to contacts

---

## 4. SQL / Query Comfort

```sql
-- Schema
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    phone_number VARCHAR(15) UNIQUE,
    name VARCHAR(100),
    profile_pic_url TEXT,
    status ENUM('ONLINE', 'OFFLINE', 'AWAY'),
    last_seen TIMESTAMP
);

CREATE TABLE chats (
    id VARCHAR(36) PRIMARY KEY,
    type ENUM('ONE_TO_ONE', 'GROUP'),
    name VARCHAR(100),  -- For groups
    created_at TIMESTAMP,
    last_message_at TIMESTAMP,
    INDEX idx_last_message (last_message_at)
);

CREATE TABLE chat_participants (
    chat_id VARCHAR(36),
    user_id VARCHAR(36),
    joined_at TIMESTAMP,
    left_at TIMESTAMP,
    is_admin BOOLEAN DEFAULT FALSE,
    is_muted BOOLEAN DEFAULT FALSE,
    PRIMARY KEY (chat_id, user_id),
    INDEX idx_user_chats (user_id, left_at)
);

CREATE TABLE messages (
    id VARCHAR(36) PRIMARY KEY,
    chat_id VARCHAR(36),
    sender_id VARCHAR(36),
    content TEXT,
    message_type ENUM('TEXT', 'IMAGE', 'VIDEO', 'DOCUMENT'),
    media_url TEXT,
    sent_at TIMESTAMP,
    reply_to_message_id VARCHAR(36),
    INDEX idx_chat_time (chat_id, sent_at DESC),
    INDEX idx_sender (sender_id)
);

CREATE TABLE message_status (
    message_id VARCHAR(36),
    user_id VARCHAR(36),
    status ENUM('SENT', 'DELIVERED', 'READ'),
    timestamp TIMESTAMP,
    PRIMARY KEY (message_id, user_id),
    INDEX idx_message (message_id)
);

-- Get user's chats (ordered by recent activity)
SELECT c.*, m.content as last_message, m.sent_at
FROM chats c
JOIN chat_participants cp ON c.id = cp.chat_id
LEFT JOIN messages m ON c.id = m.chat_id AND m.sent_at = c.last_message_at
WHERE cp.user_id = ? AND cp.left_at IS NULL
ORDER BY c.last_message_at DESC;

-- Get messages for a chat (paginated)
SELECT m.*, u.name as sender_name
FROM messages m
JOIN users u ON m.sender_id = u.id
WHERE m.chat_id = ? AND m.sent_at < ?
ORDER BY m.sent_at DESC
LIMIT 50;

-- Get unread message count per chat
SELECT m.chat_id, COUNT(*) as unread_count
FROM messages m
LEFT JOIN message_status ms ON m.id = ms.message_id AND ms.user_id = ?
WHERE m.chat_id IN (SELECT chat_id FROM chat_participants WHERE user_id = ?)
  AND m.sender_id != ?
  AND (ms.status IS NULL OR ms.status != 'READ')
GROUP BY m.chat_id;

-- Get group members
SELECT u.id, u.name, u.profile_pic_url, cp.is_admin
FROM chat_participants cp
JOIN users u ON cp.user_id = u.id
WHERE cp.chat_id = ? AND cp.left_at IS NULL;

-- Check if message delivered to all group members
SELECT COUNT(*) as delivered_count
FROM message_status
WHERE message_id = ? AND status IN ('DELIVERED', 'READ');
```

---

## 5. Concurrency Handling

### Problem 1: Duplicate Message Delivery
**Scenario**: Network retry sends same message twice

#### Solution: Idempotency Key
```java
class Message {
    String id;              // Server-generated
    String clientMessageId; // Client-generated UUID
}

public Message sendMessage(SendMessageRequest req) {
    // Check if already processed
    Message existing = messageRepo.findByClientMessageId(req.clientMessageId);
    if (existing != null) {
        return existing;  // Return existing, don't duplicate
    }
    
    Message msg = new Message(req);
    msg.id = UUID.randomUUID();
    msg.clientMessageId = req.clientMessageId;
    return messageRepo.save(msg);
}
```

### Problem 2: Concurrent Status Updates
**Scenario**: Multiple devices mark message as read simultaneously

#### Solution: Upsert with Timestamp
```sql
INSERT INTO message_status (message_id, user_id, status, timestamp)
VALUES (?, ?, 'READ', NOW())
ON DUPLICATE KEY UPDATE 
    status = 'READ', 
    timestamp = NOW();
```

```java
public void markAsRead(String messageId, String userId) {
    messageStatusRepo.upsert(messageId, userId, MessageStatusType.READ);
    
    // Notify sender via WebSocket
    Message msg = messageRepo.findById(messageId);
    webSocketService.sendToUser(msg.senderId, new ReadReceiptEvent(messageId, userId));
}
```

### Problem 3: Group Member Add/Remove Race
**Scenario**: Two admins add/remove members simultaneously

#### Solution: Optimistic Locking on Chat
```java
class Chat {
    @Version
    int version;
}

@Transactional
public void addMember(String chatId, String adminId, String newMemberId) {
    Chat chat = chatRepo.findById(chatId);
    
    // Validate admin
    if (!isAdmin(chat, adminId)) {
        throw new UnauthorizedException();
    }
    
    // Check if already member
    if (isMember(chat, newMemberId)) {
        throw new AlreadyMemberException();
    }
    
    // Add participant
    ChatParticipant cp = new ChatParticipant(chatId, newMemberId);
    participantRepo.save(cp);
    
    // Update chat (version check)
    chat.version++;
    chatRepo.save(chat);  // Fails if version changed
}
```

### Problem 4: Message Ordering
**Scenario**: Messages arrive out of order due to network delays

#### Solution: Lamport Timestamps / Sequence Numbers
```java
class Message {
    long sequenceNumber;  // Chat-specific sequence
}

class Chat {
    AtomicLong messageSequence = new AtomicLong(0);
}

public Message sendMessage(String chatId, String content) {
    Chat chat = chatRepo.findById(chatId);
    long seqNum = chat.messageSequence.incrementAndGet();
    
    Message msg = new Message(chatId, content);
    msg.sequenceNumber = seqNum;
    msg.sentAt = LocalDateTime.now();
    
    return messageRepo.save(msg);
}

// Client sorts by sequenceNumber, not sentAt
```

---

## 6. State & Validation Logic

### Message State Machine
```
NULL → SENT (message created)
SENT → DELIVERED (received by recipient)
DELIVERED → READ (opened by recipient)
```

### User Status State Machine
```
OFFLINE → ONLINE (app opened, WebSocket connected)
ONLINE → AWAY (inactive for 5 minutes)
ONLINE → OFFLINE (app closed, WebSocket disconnected)
AWAY → ONLINE (user active again)
```

### Validations
1. **Send Message**
   - User is participant of chat
   - Chat not deleted
   - Content not empty (for text)
   - Media size within limits

2. **Create Group**
   - Min 2 members (+ creator = 3 total)
   - Max 256 members
   - Group name 1-100 chars

3. **Add Member**
   - User is admin
   - New member not already in group
   - Group not at max capacity

4. **Remove Member**
   - User is admin
   - Target is not admin (or fewer admins remain)
   - Can't remove self (use leave instead)

### Edge Cases
- **User blocks another**: Don't deliver messages
- **User leaves group**: Can't send messages, but can see history
- **Last admin leaves**: Promote another member or delete group
- **Message to deleted chat**: Reject
- **Offline message queue**: Limit to 1000 messages, then drop oldest
- **Read receipt in group**: Show "Read by X" count, not individual names (privacy)
- **Typing indicator timeout**: Clear after 5 seconds of inactivity

---

## 7. Improvements

### After Core Flow

1. **Message Reactions**
   - Emoji reactions (👍, ❤️, 😂)
   - Multiple reactions per message
   - Real-time updates

2. **Message Search**
   - Full-text search in chat history
   - Elasticsearch for indexing
   - Search by sender, date, keywords

3. **Voice/Video Calls**
   - WebRTC for peer-to-peer
   - Signaling server for setup
   - TURN server for NAT traversal

4. **Message Encryption**
   - End-to-end encryption (E2EE)
   - Signal Protocol
   - Keys exchanged via server

5. **Push Notifications**
   - FCM (Firebase) for Android
   - APNs for iOS
   - Payload: sender, preview, badge count

6. **Message Sync Across Devices**
   - Multi-device support
   - Sync read status, typing, etc.
   - WebSocket per device

7. **Disappearing Messages**
   - Auto-delete after time period
   - Scheduled job or TTL in DB
   - Notify participants

8. **Chat Backup**
   - Export chat history
   - Cloud backup (Google Drive)
   - Restore on new device

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- APIs + Flows: 15 min
- Concurrency: 12 min
- SQL: 10 min
- Edge cases: 10 min

### Key Points to Emphasize
- **WebSocket** for real-time messaging
- **Message status** tracking (sent/delivered/read)
- **Fan-out** for group messages
- **Idempotency** for duplicate prevention
- **Sequence numbers** for message ordering
- **Offline queue** for message delivery

### Common Mistakes
- Not handling message ordering
- Forgetting idempotency for retries
- Missing offline message queue
- Not considering group message fan-out cost
- Overcomplicating encryption (mention, don't implement)

### Architecture Notes
- **WebSocket Server**: Maintains persistent connections
- **Message Queue**: Kafka/RabbitMQ for async processing
- **Cache**: Redis for online status, typing indicators
- **Database**: Cassandra for message storage (high write throughput)
- **Object Storage**: S3 for media files

### Scalability
- 1M concurrent users = 1M WebSocket connections
- Partition by user ID (consistent hashing)
- 10 servers × 100K connections each
- Message fan-out: Use message queue (Kafka)
- Group with 256 members = 256 writes per message
