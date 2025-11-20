# WhatsApp-like Chat Application with Clock Synchronization

A multi-client chat application implementing Cristian's clock synchronization algorithm with a Tkinter GUI.

## Features

- ✅ Multi-client support with threading
- ✅ Real-time message broadcasting
- ✅ Cristian's clock synchronization algorithm
- ✅ Tkinter GUI with chat window
- ✅ Local and synchronized time display
- ✅ Automatic periodic clock synchronization (every 5 seconds)
- ✅ Simulated clock drift

## Requirements

- Python 3.7+
- tkinter (usually included with Python)

## How to Run

### 1. Start the Server

```bash
python server.py
```

The server will start on `127.0.0.1:5555` and wait for client connections.

### 2. Start Multiple Clients

Open multiple terminals and run:

```bash
python client.py
```

Each client will:
1. Prompt for a username
2. Connect to the server
3. Open a GUI chat window
4. Automatically synchronize clock with server

### 3. Test the Application

- Send messages from different clients
- Observe real-time message broadcasting
- Watch the synchronized time update
- Notice clock synchronization happening every 5 seconds

## Architecture

### Server (`server.py`)
- Accepts multiple client connections using threading
- Implements Cristian's algorithm for clock synchronization
- Broadcasts messages to all connected clients
- Handles concurrent requests without blocking

### Client (`client.py`)
- Connects to server via TCP socket
- Tkinter GUI with:
  - Chat display area
  - Message input field
  - Local time display
  - Synchronized server time display
- Periodic clock synchronization (every 5 seconds)
- Simulated clock drift for testing
- Message timestamps using local clock

## Clock Synchronization

The application implements **Cristian's Algorithm**:

1. Client records time `t0` before sending sync request
2. Server responds with its current time `Ts`
3. Client records time `t1` after receiving response
4. Round-trip time (RTT) = `t1 - t0`
5. Estimated server time = `Ts + RTT/2`
6. Clock offset = `estimated_server_time - t1`

## Testing Multi-Client Communication

1. Run the server
2. Start 3-4 client instances
3. Send messages from different clients
4. Verify all clients receive all messages
5. Compare local vs synchronized times across clients

## Code Structure

```
.
├── server.py          # Server implementation
├── client.py          # Client with GUI
├── README.md          # This file
└── TECHNICAL_REPORT.md # Technical documentation
```

## Troubleshooting

- **Connection refused**: Make sure server is running first
- **Port already in use**: Change port in both server.py and client.py
- **GUI not showing**: Ensure tkinter is installed (`python -m tkinter`)
# whatsapp-demo
