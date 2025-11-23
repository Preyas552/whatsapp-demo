#!/usr/bin/env python3
"""
WhatsApp-like Chat Server with Cristian's Clock Synchronization
Handles multiple clients, broadcasts messages, and provides time sync
"""

import socket
import threading
import time
import json
import argparse
from datetime import datetime

class ChatServer:
    def __init__(self, host='127.0.0.1', port=5555):
        self.host = host
        self.port = port
        self.clients = {}  # Dictionary: client_socket -> username
        self.clients_lock = threading.Lock()
        self.server_socket = None
        
    def start(self):
        """Start the server and listen for connections"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print(f"[SERVER] Started on {self.host}:{self.port}")
        print(f"[SERVER] Server time: {datetime.now().strftime('%H:%M:%S')}")
        
        # Accept clients in a loop
        while True:
            try:
                client_socket, address = self.server_socket.accept()
                print(f"[SERVER] New connection from {address}")
                
                # Handle client in separate thread
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address),
                    daemon=True
                )
                client_thread.start()
                
            except Exception as e:
                print(f"[SERVER] Error accepting connection: {e}")
                break
    
    def handle_client(self, client_socket, address):
        """Handle individual client communication"""
        try:
            while True:
                data = client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                
                # Parse message
                try:
                    message = json.loads(data)
                    msg_type = message.get('type')
                    
                    if msg_type == 'LOGIN':
                        username = message.get('username', 'Unknown')
                        with self.clients_lock:
                            self.clients[client_socket] = username
                        print(f"[SERVER] {username} logged in from {address}")
                        self.broadcast_user_list()
                        
                        # Send welcome message
                        welcome_msg = {
                            'type': 'CHAT_MESSAGE',
                            'username': 'SYSTEM',
                            'text': f'Welcome to the chat, {username}!',
                            'timestamp': datetime.now().strftime('%H:%M:%S')
                        }
                        client_socket.send((json.dumps(welcome_msg) + '\n').encode('utf-8'))

                    elif msg_type == 'SYNC_REQUEST':
                        # Cristian's Algorithm: Send server time
                        self.handle_sync_request(client_socket)
                    
                    elif msg_type == 'CHAT_MESSAGE':
                        # Broadcast chat message to all clients
                        self.broadcast_message(message, client_socket)
                    
                except json.JSONDecodeError:
                    print(f"[SERVER] Invalid JSON from {address}")
                    
        except Exception as e:
            print(f"[SERVER] Error with client {address}: {e}")
        finally:
            self.remove_client(client_socket)
            print(f"[SERVER] Client {address} disconnected")
    
    def handle_sync_request(self, client_socket):
        """Handle clock synchronization using Cristian's algorithm"""
        try:
            # Get current server time in milliseconds
            server_time = int(time.time() * 1000)
            
            response = json.dumps({
                'type': 'SYNC_RESPONSE',
                'server_time': server_time
            })
            
            client_socket.send((response + '\n').encode('utf-8'))
            
        except Exception as e:
            print(f"[SERVER] Error sending sync response: {e}")
    
    def broadcast_message(self, message, sender_socket):
        """Broadcast message to all connected clients"""
        message_json = json.dumps(message)
        
        with self.clients_lock:
            for client in list(self.clients.keys()):  # Copy keys to avoid modification issues
                try:
                    client.send((message_json + '\n').encode('utf-8'))
                except Exception as e:
                    print(f"[SERVER] Error broadcasting to client: {e}")
                    self.remove_client(client)
    
    def broadcast_user_list(self):
        """Broadcast the list of active users to all clients"""
        with self.clients_lock:
            user_list = list(self.clients.values())
            
        message = json.dumps({
            'type': 'USER_LIST',
            'users': user_list
        })
        
        with self.clients_lock:
            for client in list(self.clients.keys()):
                try:
                    client.send((message + '\n').encode('utf-8'))
                except:
                    pass

    def remove_client(self, client_socket):
        """Remove disconnected client"""
        username = None
        with self.clients_lock:
            if client_socket in self.clients:
                username = self.clients[client_socket]
                del self.clients[client_socket]
        
        try:
            client_socket.close()
        except:
            pass
            
        if username:
            print(f"[SERVER] {username} removed")
            self.broadcast_user_list()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='WhatsApp-like Chat Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host IP to bind to')
    parser.add_argument('--port', type=int, default=5555, help='Port to listen on')
    args = parser.parse_args()
    
    server = ChatServer(host=args.host, port=args.port)
    server.start()
