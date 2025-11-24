# Design File System (like Google Drive)

**Role:** SDE-2 | **Year:** Dec 2024 | **Source:** Glassdoor

---

## 1. Requirements + Assumptions

### Functional Requirements
- **Upload/Download** files
- **Create folders** (nested hierarchy)
- **Share files** with users (view/edit permissions)
- **Search** files by name, type
- **Version history** (track changes)
- **Trash** (soft delete, restore)

### Non-Functional Requirements
- Support large files (up to 5GB)
- Fast search (<100ms)
- 99.9% availability
- Concurrent access handling

### Assumptions
- Storage: AWS S3 / Azure Blob
- Max file size: 5GB
- Chunked upload for large files
- Metadata in database

---

## 2. Entities & Data Models

```java
class User {
    String id;
    String email;
    long storageUsed;
    long storageQuota;
}

class File {
    String id;
    String name;
    String ownerId;
    String parentFolderId;
    FileType type;  // FILE, FOLDER
    long size;
    String storageKey;  // S3 key
    String mimeType;
    boolean isTrashed;
    LocalDateTime createdAt;
    LocalDateTime modifiedAt;
}

class FileVersion {
    String id;
    String fileId;
    int versionNumber;
    String storageKey;
    long size;
    String modifiedBy;
    LocalDateTime createdAt;
}

class Permission {
    String id;
    String fileId;
    String userId;
    PermissionType type;  // OWNER, EDITOR, VIEWER
}

enum PermissionType { OWNER, EDITOR, VIEWER }
```

---

## 3. APIs + Flow Design

### Core APIs
```java
interface FileService {
    File uploadFile(String userId, String parentFolderId, MultipartFile file);
    InputStream downloadFile(String userId, String fileId);
    File createFolder(String userId, String parentFolderId, String name);
    boolean deleteFile(String userId, String fileId);
    boolean restoreFile(String userId, String fileId);
}

interface SharingService {
    void shareFile(String ownerId, String fileId, String targetUserId, PermissionType perm);
    void revokeAccess(String ownerId, String fileId, String targetUserId);
    List<File> getSharedWithMe(String userId);
}

interface SearchService {
    List<File> searchFiles(String userId, String query, FileType type);
}
```

### Flow: Upload File
1. Validate user quota
2. Generate unique file ID
3. **Chunk upload** (for large files):
   - Split into 5MB chunks
   - Upload chunks to S3
   - Combine on completion
4. Store metadata in DB
5. Update user storage used
6. Return file ID

### Flow: Download File
1. Check user has permission (OWNER/EDITOR/VIEWER)
2. Get storage key from DB
3. Generate signed URL (S3 presigned URL)
4. Return URL or stream file

### Flow: Share File
1. Validate owner
2. Create Permission entry
3. Notify target user
4. If folder: Apply recursively to children

### Flow: Delete File
1. Check user is OWNER
2. Mark isTrashed = true
3. Move to trash (30-day retention)
4. Background job: Permanent delete after 30 days

---

## 4. SQL / Query Comfort

```sql
CREATE TABLE files (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255),
    owner_id VARCHAR(36),
    parent_folder_id VARCHAR(36),
    type ENUM('FILE', 'FOLDER'),
    size BIGINT,
    storage_key VARCHAR(500),
    is_trashed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    modified_at TIMESTAMP,
    INDEX idx_owner (owner_id),
    INDEX idx_parent (parent_folder_id),
    INDEX idx_name (name)
);

CREATE TABLE permissions (
    file_id VARCHAR(36),
    user_id VARCHAR(36),
    permission_type ENUM('OWNER', 'EDITOR', 'VIEWER'),
    PRIMARY KEY (file_id, user_id)
);

CREATE TABLE file_versions (
    id VARCHAR(36) PRIMARY KEY,
    file_id VARCHAR(36),
    version_number INT,
    storage_key VARCHAR(500),
    created_at TIMESTAMP,
    INDEX idx_file (file_id, version_number)
);

-- Get files in folder
SELECT * FROM files
WHERE parent_folder_id = ? AND is_trashed = FALSE
ORDER BY type DESC, name;

-- Check permission
SELECT permission_type FROM permissions
WHERE file_id = ? AND user_id = ?
UNION
SELECT 'OWNER' FROM files WHERE id = ? AND owner_id = ?;

-- Search files
SELECT * FROM files
WHERE owner_id = ? AND name LIKE ? AND is_trashed = FALSE
ORDER BY modified_at DESC;

-- Get folder hierarchy (recursive CTE)
WITH RECURSIVE folder_tree AS (
    SELECT id, name, parent_folder_id, 0 as depth
    FROM files WHERE id = ?
    UNION ALL
    SELECT f.id, f.name, f.parent_folder_id, ft.depth + 1
    FROM files f
    JOIN folder_tree ft ON f.parent_folder_id = ft.id
)
SELECT * FROM folder_tree;

-- Storage used by user
SELECT SUM(size) FROM files
WHERE owner_id = ? AND is_trashed = FALSE;
```

---

## 5. Concurrency Handling

### Problem: Concurrent Edits
**Scenario**: Two users edit same file simultaneously

**Solution: Versioning + Last Write Wins**
```java
@Transactional
public void updateFile(String fileId, byte[] content, String userId) {
    File file = fileRepo.findById(fileId);
    
    // Create new version
    FileVersion version = new FileVersion();
    version.fileId = fileId;
    version.versionNumber = file.currentVersion + 1;
    version.storageKey = uploadToS3(content);
    versionRepo.save(version);
    
    // Update file
    file.currentVersion++;
    file.modifiedAt = LocalDateTime.now();
    fileRepo.save(file);
}
```

### Problem: Quota Exceeded During Upload
**Solution: Pessimistic Lock**
```sql
SELECT storage_used, storage_quota FROM users
WHERE id = ? FOR UPDATE;

-- Check quota
-- Upload file
-- Update storage_used
```

### Problem: Concurrent Folder Delete
**Solution: Soft Delete + Background Cleanup**
```java
public void deleteFolder(String folderId) {
    // Mark folder and all children as trashed
    fileRepo.updateTrashed(folderId, true);
    
    // Async: Delete from S3
    asyncService.deleteFromStorage(folderId);
}
```

---

## 6. State & Validation Logic

### File States
```
NULL → ACTIVE (upload complete)
ACTIVE → TRASHED (user deletes)
TRASHED → ACTIVE (restore)
TRASHED → DELETED (permanent after 30 days)
```

### Validations
- Upload: Quota available, valid file type
- Download: User has permission
- Share: User is OWNER
- Delete: User is OWNER
- Folder operations: No circular references

### Edge Cases
- **Duplicate names**: Allow (use ID for uniqueness)
- **Folder delete**: Cascade to children
- **Share folder**: Apply to all children
- **Quota exceeded mid-upload**: Rollback
- **Concurrent renames**: Last write wins
- **Orphaned files**: Background cleanup

---

## 7. Improvements

1. **Chunked Upload**: Resume failed uploads
2. **Deduplication**: Hash-based (save storage)
3. **Compression**: Compress before upload
4. **CDN**: Serve static files via CloudFront
5. **Offline Sync**: Desktop client with sync
6. **Real-time Collaboration**: Operational Transform
7. **Audit Log**: Track all file operations
8. **Encryption**: At-rest and in-transit

---

## Interview Tips

### Time Allocation (60 min)
- Requirements: 5 min
- Entities: 8 min
- APIs + Flows: 12 min
- Concurrency: 12 min
- SQL: 10 min
- Edge cases: 8 min
- Improvements: 5 min

### Key Points
- **S3 for storage**, DB for metadata
- **Chunked upload** for large files
- **Soft delete** with trash
- **Versioning** for history
- **Permissions** (OWNER/EDITOR/VIEWER)
- **Quota management**

### Common Mistakes
- Storing files in DB (use object storage)
- Not handling quota limits
- Missing permission checks
- No versioning
- Synchronous S3 operations (use async)
