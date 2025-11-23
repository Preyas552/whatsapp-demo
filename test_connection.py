import socket
import json
import time
import threading

def test_client(username):
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('127.0.0.1', 5555))
        
        # Login
        client.send(json.dumps({'type': 'LOGIN', 'username': username}).encode('utf-8'))
        
        # Listen for a bit
        start_time = time.time()
        while time.time() - start_time < 2:
            data = client.recv(4096).decode('utf-8')
            if data:
                msg = json.loads(data)
                print(f"[{username}] Received: {msg['type']}")
                if msg['type'] == 'USER_LIST':
                    print(f"[{username}] User List: {msg['users']}")
        
        client.close()
    except Exception as e:
        print(f"[{username}] Error: {e}")

if __name__ == "__main__":
    # Start two clients
    t1 = threading.Thread(target=test_client, args=("Alice",))
    t2 = threading.Thread(target=test_client, args=("Bob",))
    
    t1.start()
    time.sleep(0.5) # Wait a bit for Alice to login
    t2.start()
    
    t1.join()
    t2.join()
