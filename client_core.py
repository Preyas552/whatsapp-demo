import socket
import threading
import time
import json
from datetime import datetime

class ChatClientCore:
    def __init__(self, host='127.0.0.1', port=5555):
        self.host = host
        self.port = port
        self.client_socket = None
        self.username = None
        self.running = False
        
        # Clock synchronization
        self.time_offset = 0
        self.local_drift = 0
        
        # Callbacks
        self.on_message_received = None
        self.on_user_list_updated = None
        self.on_connection_error = None
        
    def connect(self, username):
        """Connect to the server"""
        self.username = username
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.running = True
            
            # Send LOGIN message
            login_msg = json.dumps({
                'type': 'LOGIN',
                'username': self.username
            })
            self.client_socket.send((login_msg + '\n').encode('utf-8'))
            
            # Start threads
            threading.Thread(target=self.receive_messages, daemon=True).start()
            threading.Thread(target=self.periodic_sync, daemon=True).start()
            
            # Initial sync
            self.sync_clock()
            
            return True
        except Exception as e:
            if self.on_connection_error:
                self.on_connection_error(str(e))
            return False
            
    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
                
    def get_local_time(self):
        """Get local time with simulated drift"""
        return int(time.time() * 1000) + self.local_drift
    
    def get_synced_time(self):
        """Get synchronized time using offset"""
        return self.get_local_time() + self.time_offset
        
    def sync_clock(self):
        """Synchronize clock with server using Cristian's algorithm"""
        try:
            t0 = self.get_local_time()
            
            request = json.dumps({'type': 'SYNC_REQUEST'})
            self.client_socket.send(request.encode('utf-8'))
            
        except Exception as e:
            print(f"[CORE] Sync request error: {e}")

    def periodic_sync(self):
        """Periodically sync clock every 5 seconds"""
        while self.running:
            time.sleep(5)
            if self.running:
                self.sync_clock()
                self.local_drift += 10  # Simulate drift
                
    def send_message(self, text):
        """Send chat message"""
        if not text.strip() or not self.running:
            return
            
        try:
            local_time = self.get_local_time()
            timestamp = datetime.fromtimestamp(local_time / 1000).strftime('%H:%M:%S')
            
            message = json.dumps({
                'type': 'CHAT_MESSAGE',
                'username': self.username,
                'text': text,
                'timestamp': timestamp
            })
            
            self.client_socket.send((message + '\n').encode('utf-8'))
        except Exception as e:
            if self.on_connection_error:
                self.on_connection_error(f"Send failed: {e}")

    def receive_messages(self):
        """Receive messages loop"""
        buffer = ""
        while self.running:
            try:
                data = self.client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                
                buffer += data
                
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if not line.strip():
                        continue
                        
                    try:
                        message = json.loads(line)
                        msg_type = message.get('type')
                        
                        if msg_type == 'CHAT_MESSAGE':
                            if self.on_message_received:
                                self.on_message_received(message)
                                
                        elif msg_type == 'USER_LIST':
                            if self.on_user_list_updated:
                                self.on_user_list_updated(message.get('users', []))
                                
                        elif msg_type == 'SYNC_RESPONSE':
                            t1 = self.get_local_time()
                            server_time = message.get('server_time')
                            
                            if hasattr(self, 'last_sync_request_time'):
                                rtt = t1 - self.last_sync_request_time
                                estimated_server_time = server_time + (rtt // 2)
                                self.time_offset = estimated_server_time - t1
                                
                    except json.JSONDecodeError:
                        print(f"[CORE] JSON Decode Error: {line}")
                    
            except Exception as e:
                if self.running:
                    print(f"[CORE] Receive error: {e}")
                    if self.on_connection_error:
                        self.on_connection_error(str(e))
                break
        
        self.running = False

    # Override sync_clock to set the timestamp
    def sync_clock(self):
        try:
            self.last_sync_request_time = self.get_local_time()
            request = json.dumps({'type': 'SYNC_REQUEST'})
            self.client_socket.send((request + '\n').encode('utf-8'))
        except Exception as e:
            print(f"[CORE] Sync request error: {e}")
