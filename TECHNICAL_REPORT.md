# Technical Report: WhatsApp-like Chat Application

## 1. System Architecture

### Overview
The application follows a client-server architecture where multiple clients communicate through a central server. The server handles message broadcasting and clock synchronization requests concurrently using Python threading.

### Components
- **Server**: Central hub managing client connections, message broadcasting, and time synchronization
- **Client**: GUI application with chat interface and clock synchronization capabilities
- **Protocol**: JSON-based message format over TCP sockets

## 2. Server-Client Communication

### Connection Establishment
- Server listens on TCP port 5555
- Each client connection spawns a dedicated thread
- Thread-safe client list management using locks

### Message Types
1. **SYNC_REQUEST**: Client requests server time for synchronization
2. **SYNC_RESPONSE**: Server responds with current timestamp
3. **CHAT_MESSAGE**: User messages with username and timestamp

### Broadcasting Mechanism
When a client sends a message:
1. Server receives message from sender
2. Server iterates through all connected clients
3. Message is sent to each client (including sender)
4. Failed sends trigger client removal

## 3. Cristian's Clock Synchronization Algorithm

### Implementation
```
Client side:
1. Record local time t0
2. Send SYNC_REQUEST to server
3. Receive server_time from server
4. Record local time t1
5. Calculate RTT = t1 - t0
6. Estimate server time = server_time + RTT/2
7. Calculate offset = estimated_server_time - t1
8. Apply offset to future time readings
```

### Periodic Synchronization
- Clients automatically sync every 5 seconds
- Compensates for network latency using RTT/2
- Maintains time offset for synchronized time display

### Clock Drift Simulation
- Each client simulates 10ms drift per sync cycle
- Demonstrates need for periodic synchronization
- Shows offset correction in real-time

## 4. Threading and Concurrency

### Server Threading
- **Main thread**: Accepts new connections
- **Client threads**: One per connected client, handles messages
- **Thread safety**: Mutex locks protect shared client list

### Client Threading
- **Main thread**: Runs Tkinter GUI event loop
- **Receive thread**: Listens for incoming messages
- **Sync thread**: Performs periodic clock synchronization
- **Daemon threads**: Automatically terminate when GUI closes

### Concurrency Benefits
- Non-blocking message handling
- Simultaneous client support
- Responsive GUI during network operations

## 5. GUI Implementation

### Tkinter Components
- **ScrolledText**: Chat message display (read-only)
- **Entry**: Message input field
- **Labels**: Time displays (local and synchronized)
- **Frames**: Layout organization

### Real-time Updates
- Time labels update every second
- Messages appear immediately upon receipt
- Auto-scroll to latest message

## 6. Key Features

### Implemented
✅ Multi-client support with threading  
✅ Message broadcasting to all clients  
✅ Cristian's clock synchronization  
✅ Tkinter GUI with chat interface  
✅ Local and synchronized time display  
✅ Message timestamps  
✅ Periodic clock synchronization  
✅ Clock drift simulation  

### Technical Highlights
- JSON message serialization
- Thread-safe socket operations
- Graceful connection handling
- Error recovery mechanisms

## 7. Testing Results

### Multi-Client Test
- Successfully tested with 4 concurrent clients
- Messages broadcast to all clients instantly
- No message loss or duplication observed

### Clock Synchronization Test
- Initial sync establishes baseline offset
- Periodic syncs maintain accuracy
- Drift simulation shows offset changes
- RTT compensation improves accuracy

## 8. Conclusion

The application successfully demonstrates:
- Distributed client-server communication
- Concurrent request handling with threading
- Clock synchronization using Cristian's algorithm
- Real-time GUI updates with Tkinter

The implementation provides a foundation for understanding distributed systems, network programming, and time synchronization in real-world applications.
