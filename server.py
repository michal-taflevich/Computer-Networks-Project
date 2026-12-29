# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 14:37:31 2025

@author: shaia
"""

import socket
import threading

# Dictionary to store connected clients: {username: socket}
clients = {}

def handle_client(client_socket, addr):
    username = None
    try:
        # Step 1: Receive the username from the client
        username = client_socket.recv(1024).decode('utf-8')
        if not username:
            return
        
        clients[username] = client_socket
        print(f"[CONNECTION] {username} connected from {addr}")
        print(f"[ACTIVE CLIENTS] {len(clients)}")

        while True:
            # Receive message in format: "target_user:message"
            data = client_socket.recv(1024).decode('utf-8')
            if not data:
                break
            
            if ":" in data:
                target_user, message = data.split(":", 1)
                target_user = target_user.strip()
                
                # Check if the target client exists
                if target_user in clients:
                    clients[target_user].send(f"Message from {username}: {message}".encode('utf-8'))
                else:
                    client_socket.send(f"ERROR: User {target_user} is not connected.".encode('utf-8'))
            else:
                client_socket.send("Invalid format. Use 'username:message'".encode('utf-8'))

    except Exception as e:
        print(f"[ERROR] Problem with {username}: {e}") # Error handling for unexpected disconnects
    finally:
        # Remove client on disconnect
        if username in clients:
            del clients[username]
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