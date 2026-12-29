# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 14:43:48 2025

@author: shaia
"""

import socket
import threading

def receive_messages(client_socket):
    """Function to run in the background and wait for incoming messages"""
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
        except OSError:
            message = ""
        # An empty message means that the connection was closed
        if not message:
            print("\n[SYSTEM] Connection to server lost.")
            break
        print(f"\n{message}")
        print("Send message (target:message): ", end="")

def start_client():
    # Create TCP Socket
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect(('127.0.0.1', 5555))
    except:
        print("Could not connect to server. Make sure the server is running.")
        return

    # Ask for a name until the server accepts it
    while True:
        username = input("Enter your username: ").strip()
        if not username:
            continue
        try:
            client.send(username.encode('utf-8'))
            reply = client.recv(1024).decode('utf-8')
        except OSError:
            reply = ""
        if not reply:
            print("[SYSTEM] Connection to server lost.")
            return
        print(reply)
        if reply.startswith("Welcome"):
            break

    # Start thread for receiving messages
    thread = threading.Thread(target=receive_messages, args=(client,))
    thread.daemon = True 
    thread.start()

    print("Instructions: To send a message type 'username:message'. Type 'quit' to exit.")
    
    while True:
        msg = input("Send message (target:message): ")
        if msg.lower() == 'quit':
            break
        if msg:
            try:
                client.send(msg.encode('utf-8'))
            except OSError:
                print("[SYSTEM] Message not sent: no connection to the server.")
                break

    client.close()

if __name__ == "__main__":
    start_client()