# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 14:37:31 2025

@author: shaia
"""

import socket
import threading

# Dictionary to store connected clients: {username: socket}
clients = {}
# Each client has its own thread, so the dictionary is only used while holding this lock
clients_lock = threading.Lock()

def add_client(username, client_socket):
    """Welcome the client and add it under this name. Returns False if the name is already taken."""
    with clients_lock:
        if username in clients:
            return False
        # Sent before the name is added, so it always arrives before other users' messages
        client_socket.send(f"Welcome, {username}!".encode('utf-8'))
        clients[username] = client_socket
        print(f"[ACTIVE CLIENTS] {len(clients)}")
        return True

def remove_client(username):
    with clients_lock:
        del clients[username]

def send_to_client(username, text):
    """Send text to a connected client. Returns False if the client is not connected."""
    with clients_lock:
        target_socket = clients.get(username)
    if target_socket is None:
        return False
    try:
        target_socket.send(text.encode('utf-8'))
        return True
    except OSError: # The client disconnected just now
        return False

def receive_username(client_socket):
    """Receive names until one is free. Returns None if the client disconnects."""
    while True:
        username = client_socket.recv(1024).decode('utf-8').strip()
        if not username:
            return None
        if add_client(username, client_socket):
            return username
        client_socket.send(f"ERROR: The username {username} is already taken.".encode('utf-8'))

def handle_client(client_socket, addr):
    username = None
    try:
        # Step 1: Receive the username from the client
        username = receive_username(client_socket)
        if username is None:
            return
        print(f"[CONNECTION] {username} connected from {addr}")

        while True:
            # Receive message in format: "target_user:message"
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break
            
            if ":" in data:
                target_user, message = data.split(":", 1)
                target_user = target_user.strip()
                
                # Check if the target client exists
                if not send_to_client(target_user, f"Message from {username}: {message}"):
                    client_socket.send(f"ERROR: User {target_user} is not connected.".encode('utf-8'))
            else:
                client_socket.send("Invalid format. Use 'username:message'".encode('utf-8'))

    except Exception as e:
        print(f"[ERROR] Problem with {username}: {e}") # Error handling for unexpected disconnects
    finally:
        # Remove client on disconnect
        if username is not None:
            remove_client(username)
            print(f"[DISCONNECT] {username} disconnected.")
        client_socket.close()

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