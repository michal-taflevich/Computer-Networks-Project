# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 14:37:31 2025

@author: shaia
"""

import socket
import threading

class Client:
    """A connected client. TCP is a stream of bytes, so every message ends with a newline."""
    def __init__(self, client_socket):
        self.socket = client_socket
        self.reader = client_socket.makefile('r', encoding='utf-8', errors='replace', newline='\n')
        # Several threads can send to the same client, and their messages must not mix
        self.send_lock = threading.Lock()

    def send(self, text):
        with self.send_lock:
            self.socket.sendall((text + "\n").encode('utf-8'))

    def receive(self):
        """Wait for one whole message. Returns None if the client disconnected."""
        line = self.reader.readline()
        return line.rstrip("\r\n") if line else None

    def close(self):
        self.reader.close()
        self.socket.close()

# Dictionary to store connected clients: {username: Client}
clients = {}
# Each client has its own thread, so the dictionary is only used while holding this lock
clients_lock = threading.Lock()

def add_client(username, client):
    """Welcome the client and add it under this name. Returns False if the name is already taken."""
    with clients_lock:
        if username in clients:
            return False
        # Sent before the name is added, so it always arrives before other users' messages
        client.send(f"Welcome, {username}!")
        clients[username] = client
        print(f"[ACTIVE CLIENTS] {len(clients)}")
        return True

def remove_client(username):
    with clients_lock:
        del clients[username]

def send_to_client(username, text):
    """Send text to a connected client. Returns False if the client is not connected."""
    with clients_lock:
        target = clients.get(username)
    if target is None:
        return False
    try:
        target.send(text)
        return True
    except OSError: # The client disconnected just now
        return False

def receive_username(client):
    """Receive names until one is valid and free. Returns None if the client disconnects."""
    while True:
        username = client.receive()
        if username is None:
            return None
        username = username.strip()
        # The ':' separates the target user from the message
        if not username or ":" in username:
            client.send("ERROR: The username can't be empty or contain ':'.")
        elif add_client(username, client):
            return username
        else:
            client.send(f"ERROR: The username {username} is already taken.")

def handle_client(client_socket, addr):
    client = Client(client_socket)
    username = None
    try:
        # Step 1: Receive the username from the client
        username = receive_username(client)
        if username is None:
            return
        print(f"[CONNECTION] {username} connected from {addr}")

        while True:
            # Receive message in format: "target_user:message"
            data = client.receive()
            if data is None:
                break
            
            if ":" in data:
                target_user, message = data.split(":", 1)
                target_user = target_user.strip()
                
                # Check if the target client exists
                if not send_to_client(target_user, f"Message from {username}: {message}"):
                    client.send(f"ERROR: User {target_user} is not connected.")
            else:
                client.send("Invalid format. Use 'username:message'")

    except Exception as e:
        print(f"[ERROR] Problem with {username}: {e}") # Error handling for unexpected disconnects
    finally:
        # Remove client on disconnect
        if username is not None:
            remove_client(username)
            print(f"[DISCONNECT] {username} disconnected.")
        client.close()

def start_server():
    # Create TCP Socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', 5555))
    server.listen(5) # Allow a queue for 5+ clients
    print("[STARTING] Server is listening on 127.0.0.1:5555")

    while True:
        conn, addr = server.accept()
        # Create a new Thread for each client
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

if __name__ == "__main__":
    start_server()