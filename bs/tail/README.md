# Real-Time Log Watcher

A high-performance, real-time log monitoring solution similar to `tail -f`, built with Python FastAPI and WebSocket for streaming log updates to web clients.

## Features

- **Real-time streaming**: Updates are pushed to clients instantly using WebSockets
- **Efficient for large files**: Optimized algorithm to read last N lines without loading entire file
- **Multiple client support**: Handle multiple concurrent connections
- **No page refresh**: Updates stream continuously without reloading
- **Beautiful UI**: Modern, responsive interface with auto-scroll and connection status
- **Reconnection logic**: Automatic reconnection on connection loss
- **Memory efficient**: Only transmits new content, not the entire file

## Architecture

### Server (`server.py`)
- **LogFileReader**: Efficiently reads last N lines from files (optimized for GB-sized files)
- **LogFileMonitor**: Monitors file changes and broadcasts to subscribers
- **WebSocket endpoint**: Handles real-time bidirectional communication
- **Connection management**: Tracks and manages multiple client connections

### Client (`client.html`)
- **WebSocket client**: Maintains persistent connection to server
- **Auto-scroll**: Automatically scrolls to show new entries
- **Connection status**: Visual indicator of connection state
- **Responsive design**: Modern UI with smooth animations

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Start the Server

```bash
# Default (monitors test.log)
python server.py

# Or specify a custom log file
LOG_FILE_PATH=/path/to/your/logfile.log python server.py
```

The server will start on `http://localhost:8000`

### 2. Generate Test Logs (Optional)

In a separate terminal, run the log generator:

```bash
# Create initial log file and continuously append entries
python log_generator.py

# Create initial file only
python log_generator.py --mode init --lines 50

# Generate a burst of entries
python log_generator.py --mode burst --burst-count 200

# Continuous mode with custom interval
python log_generator.py --mode continuous --interval 0.5
```

### 3. View Logs in Browser

Open your browser and navigate to:
```
http://localhost:8000
```

You'll see:
- Last 10 lines when first loading the page
- Real-time updates as new log entries are added
- Connection status indicator
- Line count and last update timestamp

## Testing

### Test Multiple Clients
Open multiple browser tabs to `http://localhost:8000` to test concurrent connections.

### Test Large Files
```bash
# Generate a large log file
python log_generator.py --mode burst --burst-count 10000
```

### Test Performance
The solution efficiently handles:
- Large files (several GB)
- High-frequency updates
- Multiple concurrent clients

## Design Decisions

### 1. Efficient Last N Lines Reading
- Reads file from end in chunks
- Doesn't load entire file into memory
- O(n) complexity where n is number of lines to retrieve

### 2. WebSocket for Real-time Updates
- Server pushes updates immediately
- No polling overhead
- Bidirectional communication for keepalive

### 3. File Monitoring Strategy
- Polls file for changes at configurable interval
- Tracks file position to read only new content
- Handles file rotations gracefully

### 4. Connection Management
- Automatic cleanup of disconnected clients
- Start/stop monitoring based on active connections
- Graceful shutdown handling

## Configuration

Environment variables:
- `LOG_FILE_PATH`: Path to the log file to monitor (default: `test.log`)

Server configuration (in `server.py`):
- `chunk_size`: Size of chunks when reading file (default: 8192 bytes)
- `poll_interval`: File polling interval (default: 0.1 seconds)

## API Endpoints

- `GET /`: Serves the web client interface
- `WebSocket /ws`: Real-time log streaming endpoint

## WebSocket Protocol

### Client → Server
- `"ping"`: Keepalive message

### Server → Client
```json
{
  "type": "initial",  // or "update"
  "lines": ["log line 1", "log line 2"],
  "timestamp": "2024-01-15T10:30:00"
}
```

## Performance Optimizations

1. **Chunked file reading**: Reads file in configurable chunks
2. **Position tracking**: Only reads new content after initial load
3. **Efficient broadcasting**: Single read, multiple sends
4. **Connection pooling**: Reuses connections for multiple clients
5. **Smart polling**: Stops monitoring when no clients connected

## Error Handling

- Handles missing log files gracefully
- Automatic reconnection on connection loss
- Graceful degradation on errors
- Comprehensive error logging

## Security Considerations

- Input validation for file paths
- No execution of log content
- HTML escaping to prevent XSS
- Rate limiting can be added if needed

## Future Enhancements

- [ ] Log filtering by level/pattern
- [ ] Search functionality
- [ ] Download logs
- [ ] Multiple file monitoring
- [ ] Log rotation handling
- [ ] Authentication/authorization
- [ ] Compression for large transfers
- [ ] Configurable buffer size

## License

MIT
