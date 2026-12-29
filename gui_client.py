# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 16:46:56 2026

@author: shaia
"""

import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog

class ChatClientGUI:
    def __init__(self, host='127.0.0.1', port=5555):
        # הקמת החלון הגרפי (מוסתר עד שמתחברים)
        self.root = tk.Tk()
        self.root.withdraw()

        username = self.ask_username()
        if not username:
            self.root.destroy()
            return

        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client_socket.connect((host, port))
            # השרת מצפה שההודעה הראשונה תהיה שם המשתמש
            self.client_socket.send(username.encode('utf-8'))
        except OSError:
            messagebox.showerror("Error", "Could not connect to server. Make sure the server is running.")
            self.root.destroy()
            return

        self.root.title(f"{username} - Chat Project - Group 03")
        self.root.deiconify()

        # אזור התצוגה של ההודעות
        self.chat_area = scrolledtext.ScrolledText(self.root, state='disabled', width=50, height=20)
        self.chat_area.pack(padx=10, pady=10)

        # הסבר קצר איך שולחים הודעה
        tk.Label(self.root, text="To send a message, type username:message").pack(padx=10, anchor=tk.W)

        # תיבת הקלט להודעה
        self.msg_entry = tk.Entry(self.root, width=40)
        self.msg_entry.pack(padx=10, pady=5, side=tk.LEFT)
        self.msg_entry.bind("<Return>", lambda event: self.send_msg()) # שליחה ב-Enter

        # כפתור שליחה
        self.send_button = tk.Button(self.root, text="Send", command=self.send_msg)
        self.send_button.pack(padx=10, pady=5, side=tk.LEFT)

        # הפעלת Thread לקבלת הודעות מהשרת כדי שהחלון לא ייתקע
        thread = threading.Thread(target=self.receive_msg, daemon=True)
        thread.start()

        self.root.mainloop()

    def ask_username(self):
        """Ask for a name until it is valid. Returns None if the user cancels."""
        prompt = "Enter your username:"
        while True:
            username = simpledialog.askstring("Chat Project - Group 03", prompt, parent=self.root)
            if username is None:
                return None
            username = username.strip()
            # נקודתיים מפרידות בין שם הנמען להודעה, ולכן אסורות בשם
            if username and ":" not in username:
                return username
            prompt = "The username can't be empty or contain ':'.\nEnter your username:"

    def send_msg(self):
        message = self.msg_entry.get()
        if message:
            try:
                self.client_socket.send(message.encode('utf-8'))
                self.msg_entry.delete(0, tk.END)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to send: {e}")

    def receive_msg(self):
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
            except OSError:
                message = ""
            # הודעה ריקה אומרת שהחיבור נסגר
            if not message:
                self.root.after(0, self.connection_lost)
                break
            # את הממשק הגרפי מעדכנים רק מה-Thread הראשי, בעזרת after
            self.root.after(0, self.show_message, message)

    def show_message(self, message):
        self.chat_area.configure(state='normal')
        self.chat_area.insert(tk.END, message + "\n")
        self.chat_area.configure(state='disabled')
        self.chat_area.yview(tk.END)

    def connection_lost(self):
        self.show_message("[SYSTEM] Connection to server lost.")
        self.msg_entry.configure(state='disabled')
        self.send_button.configure(state='disabled')

if __name__ == "__main__":
    ChatClientGUI()