# TCP Chat and Traffic Analysis

A private chat for several users, written in Python directly on TCP sockets, together with Wireshark captures that show what the traffic looks like on the network.

Final project in the Computer Networks course, B.Sc. Computer Science, HIT (Holon Institute of Technology).

[![A message travels from User1, through the server, to User2](demo/demo.gif)](demo/demo.mp4)

*Follow one message through the chat. Click the animation for the full-quality video.*

## Run the chat

You need Python 3. There is nothing else to install: the chat uses only the standard library. On Linux, Tkinter may be a separate package (`python3-tk`).

1. Start the server and leave it running:

   ```
   python server.py
   ```

2. Open a chat window for each user, each from its own terminal:

   ```
   python gui_client.py
   ```

3. Choose a username, write the recipient's name in **To**, and send a message.

The server listens on `127.0.0.1:5555`, so all the users run on the same computer. `python client.py` opens a text version, where a message is written as `username:message`.

## How it works

```
 chat window ──┐                       ┌── thread for user 1
 chat window ──┼── TCP ──  server.py ──┼── thread for user 2
 text client ──┘                       └── thread for user 3
```

- **Many users at once.** The server runs a thread for each client. A lock protects the list of connected users, which all the threads share.
- **Private messages.** A client sends `username:message`, and the server passes the message only to that user. If the user isn't connected, the sender is told.
- **Whole messages.** TCP delivers a stream of bytes with no boundaries between messages. Every message ends with a newline, so long messages arrive complete and quick ones don't run together.
- **Unique names.** The server refuses a name that is already connected, and the client asks for another one.
- **A window that stays responsive.** The chat window receives messages in a background thread and updates the screen only from the main one. Hebrew messages are shown right to left.

## Traffic analysis

The captures open in [Wireshark](https://www.wireshark.org/). They also contain other traffic from the same computer, so start with the filter.

| Capture | What it shows | Filter |
|---|---|---|
| `Chat_Project_Capture.pcap` | Five users connecting to the chat, each with a TCP three-way handshake, and their messages | `tcp.port == 5555` |
| `group03_capture.pcap` | Packets built by hand in the notebook, carrying the messages from the CSV file | `tcp.port == 12345` |

The notebook, `raw_tcp_ip_notebook_fallback_annotated-v1.ipynb`, reads HTTP-style messages from `group03_http_input.csv`, wraps each one in TCP and IP headers and sends it over the loopback interface. It was provided as a course template. To run it you need Jupyter, `pandas` and administrator rights, and on Windows also `scapy` and Npcap.

## Team

Built together by Michal Taflevich and Shai Ankonina.
