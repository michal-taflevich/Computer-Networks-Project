# Multi-Client Chat & TCP/IP Traffic Analysis

Final project in the Computer Networks course — B.Sc. Computer Science, HIT (Holon Institute of Technology).

## Part 1 — Packet Encapsulation & Capture
- Built a CSV of HTTP application-layer messages (`group03_http_input.csv`)
- Encapsulated each message into TCP/IP packets in a Jupyter notebook
- Captured and analyzed the traffic in Wireshark (`group03_capture.pcap`)

## Part 2 — Multi-Client Chat Application
A TCP chat system in Python, built with sockets only (no networking frameworks).

- **Server** (`server.py`) — handles each client in its own thread, so several users can chat at the same time
- **Private messages** — send `username:message` to reach a specific user
- **GUI client** (`gui_client.py`) — graphical chat window built with Tkinter
- **Text client** (`client.py`) — basic command-line version
- **Traffic analysis** — captured the chat in Wireshark (`Chat_Project_Capture.pcap`) and analyzed it up to the network layer, including the TCP three-way handshake

## How to Run
1. Start the server: `python server.py` (listens on port 5555)
2. Open one or more clients: `python gui_client.py`
3. Enter a username and start chatting

## Possible Improvements
- Protect the shared clients dictionary with a lock to avoid race conditions
- Add message framing so long messages aren't split across `recv()` calls
- Reject duplicate usernames

## Tech
Python · Sockets · Multi-threading · Tkinter · Wireshark · Jupyter

## Team
Group project (Group 03), Computer Networks course, HIT.
- Michal Taflevich
- Shai Ankonina

Original repository: [shaiankonina175/Computer-Networks-Project](https://github.com/shaiankonina175/Computer-Networks-Project)
