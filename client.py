# -*- coding: utf-8 -*-
"""
Created on Thu Dec 18 14:43:48 2025

@author: shaia
"""

import socket
import threading

def send_message(client_socket, message):
    """Send one message. The newline marks where it ends."""
    client_socket.sendall((message + "\n").encode('utf-8'))

def receive_messages(reader):
    """Function to run in the background and wait for incoming messages"""
    while True:
        try:
            message = reader.readline()
        except OSError:
            message = ""
        # An empty message means that the connection was closed
        if not message:
            print("\n[SYSTEM] Connection to server lost.")
            break
        message = message.rstrip("\n")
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

    # Reads whole messages: one line from the server is one message
    reader = client.makefile('r', encoding='utf-8', newline='\n')

    # Ask for a name until the server accepts it
    while True:
        username = input("Enter your username: ").strip()
        if not username:
            continue
        try:
            send_message(client, username)
            reply = reader.readline().rstrip("\n")
        except OSError:
            reply = ""
        if not reply:
            print("[SYSTEM] Connection to server lost.")
            return
        print(reply)
        if reply.startswith("Welcome"):
            break

    # Start thread for receiving messages
    thread = threading.Thread(target=receive_messages, args=(reader,))
    thread.daemon = True 
    thread.start()

    print("Instructions: To send a message type 'username:message'. Type 'quit' to exit.")
    
    while True:
        msg = input("Send message (target:message): ")
        if msg.lower() == 'quit':
            break
        if msg:
            try:
                send_message(client, msg)
            except OSError:
                print("[SYSTEM] Message not sent: no connection to the server.")
                break

    client.close()

if __name__ == "__main__":
    start_client()