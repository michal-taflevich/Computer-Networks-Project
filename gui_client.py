# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 16:46:56 2026

@author: shaia
"""

import ctypes
import socket
import threading
import tkinter as tk
import unicodedata
from tkinter import font as tkfont, messagebox, simpledialog

# צבעים
BACKGROUND = "#EEF2F6"
WHITE = "#FFFFFF"
SENT_BUBBLE = "#D3E0EC"
BORDER = "#C3CFDB"
TEXT = "#22344A"
MUTED_TEXT = "#56687B"
ACCENT = "#2F5378"

# ל-Cambria אין אותיות עבריות, ובלעדיהן Windows הופך את סדר המילים
FONT = "Cambria"
HEBREW_FONT = "Segoe UI"

# סימנים בלתי נראים שעוטפים שורה שנקראת מימין לשמאל
RTL_START = "\u202b"
RTL_END = "\u202c"

# כך השרת מתחיל כל הודעה שהוא מעביר ממשתמש אחר
INCOMING_PREFIX = "Message from "

def enable_sharp_text():
    """Ask Windows not to stretch the window like an image, which blurs the text."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass # לא Windows, או גרסה ישנה שלו

def is_hebrew(char):
    return unicodedata.bidirectional(char) == "R"

def reads_right_to_left(text):
    """The first letter decides the direction, so a Hebrew sentence may include English words."""
    for char in text:
        if char.isalpha():
            return is_hebrew(char)
    return False

class ChatClientGUI:
    def __init__(self, host='127.0.0.1', port=5555):
        # הקמת החלון הגרפי (מוסתר עד שמתחברים)
        enable_sharp_text()
        self.root = tk.Tk()
        self.root.withdraw()

        username = self.ask_username()
        if not username:
            self.root.destroy()
            return

        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.client_socket.connect((host, port))
            # כל שורה שמגיעה מהשרת היא הודעה אחת שלמה
            self.reader = self.client_socket.makefile('r', encoding='utf-8', newline='\n')
            # השרת מצפה שההודעה הראשונה תהיה שם המשתמש
            while not self.register(username):
                username = self.ask_username(f"The username {username} is already taken.\nEnter another username:")
                if not username:
                    self.client_socket.close()
                    self.root.destroy()
                    return
        except OSError:
            messagebox.showerror("Error", "Could not connect to server. Make sure the server is running.")
            self.root.destroy()
            return

        self.root.title(f"{username} - Chat Project - Group 03")
        self.root.deiconify()

        self.build_window(username)
        self.add_message("note", "", f"Connected. You are {username}.")

        # הפעלת Thread לקבלת הודעות מהשרת כדי שהחלון לא ייתקע
        thread = threading.Thread(target=self.receive_msg, daemon=True)
        thread.start()

        self.root.mainloop()

    def px(self, size):
        """Convert a size to pixels according to the display scaling (100%, 125%...)."""
        return round(size * self.scale)

    def font_for(self, text, size, *style):
        """Return a font that has the letters of the text."""
        family = HEBREW_FONT if any(map(is_hebrew, text)) else FONT
        return (family, -self.px(size), *style) # מספר שלילי = גודל בפיקסלים

    def build_window(self, username):
        self.scale = max(1, self.root.winfo_fpixels("1i") / 96)

        self.margin = self.px(20)   # רווח מצדי החלון
        self.padding = self.px(12)  # רווח בין הטקסט לשולי הבועה

        self.root.geometry(f"{self.px(460)}x{self.px(620)}")
        self.root.minsize(self.px(380), self.px(420))
        self.root.configure(bg=BACKGROUND)

        # כותרת עם שם המשתמש
        header = tk.Frame(self.root, bg=WHITE)
        header.pack(fill=tk.X)
        tk.Label(header, text=username, font=self.font_for(username, 26), bg=WHITE, fg=TEXT).pack(padx=self.margin, pady=self.px(8), anchor=tk.W)
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill=tk.X)

        # אזור הכתיבה: למי שולחים, ההודעה וכפתור שליחה
        composer = tk.Frame(self.root, bg=WHITE)
        composer.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Frame(self.root, bg=BORDER, height=1).pack(side=tk.BOTTOM, fill=tk.X)
        fields = tk.Frame(composer, bg=WHITE)
        fields.pack(fill=tk.X, padx=self.margin, pady=(self.px(10), self.px(16)))
        fields.columnconfigure(1, weight=1)
        self.to_entry = self.add_field(fields, "To", column=0, width=9)
        self.msg_entry = self.add_field(fields, "Message", column=1, width=20)
        self.send_button = tk.Button(fields, text="Send", command=self.send_msg, font=self.font_for("Send", 16),
                                     bg=ACCENT, fg=WHITE, activebackground=TEXT, activeforeground=WHITE,
                                     disabledforeground=BORDER, relief=tk.FLAT, borderwidth=0, padx=self.px(18))
        self.send_button.grid(row=1, column=2, sticky=tk.NS)
        self.to_entry.bind("<Return>", lambda event: self.msg_entry.focus_set())
        self.msg_entry.bind("<Return>", lambda event: self.send_msg()) # שליחה ב-Enter
        self.to_entry.focus_set()

        # אזור התצוגה של ההודעות
        self.messages = []
        self.next_y = self.margin
        scrollbar = tk.Scrollbar(self.root)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_area = tk.Canvas(self.root, bg=BACKGROUND, highlightthickness=0, yscrollcommand=scrollbar.set)
        self.chat_area.pack(fill=tk.BOTH, expand=True)
        scrollbar.configure(command=self.chat_area.yview)
        self.chat_area.bind("<Configure>", lambda event: self.redraw_messages())
        # גלגלת העכבר: ב-Windows וב-Mac, ובנפרד ב-Linux
        self.root.bind("<MouseWheel>", lambda event: self.chat_area.yview_scroll(-1 if event.delta > 0 else 1, "units"))
        self.root.bind("<Button-4>", lambda event: self.chat_area.yview_scroll(-1, "units"))
        self.root.bind("<Button-5>", lambda event: self.chat_area.yview_scroll(1, "units"))
        self.root.update_idletasks()

    def add_field(self, parent, label, column, width):
        """Add a labelled text field to the writing area and return it."""
        tk.Label(parent, text=label, font=self.font_for(label, 14), bg=WHITE, fg=MUTED_TEXT).grid(row=0, column=column, sticky=tk.W)
        box = tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT)
        box.grid(row=1, column=column, sticky=tk.EW, padx=(0, self.px(10)))
        content = tk.StringVar(box)
        entry = tk.Entry(box, textvariable=content, width=width, font=self.font_for("", 16), bg=WHITE, fg=TEXT, insertbackground=TEXT,
                         disabledbackground=WHITE, relief=tk.FLAT, highlightthickness=0)
        entry.pack(fill=tk.X, padx=self.px(8), pady=self.px(6))
        # הגופן מתאים את עצמו לשפה שכותבים בה
        content.trace_add("write", lambda *args: entry.configure(font=self.font_for(content.get(), 16)))
        # המסגרת מתכהה כשכותבים בשדה
        entry.bind("<FocusIn>", lambda event: box.configure(highlightbackground=ACCENT))
        entry.bind("<FocusOut>", lambda event: box.configure(highlightbackground=BORDER))
        return entry

    def send_line(self, text):
        """Send one message. The newline marks where it ends."""
        self.client_socket.sendall((text + "\n").encode('utf-8'))

    def register(self, username):
        """Send the name to the server. Returns False if the name is already taken."""
        self.send_line(username)
        reply = self.reader.readline()
        if not reply:
            raise ConnectionError("The server closed the connection")
        return reply.startswith("Welcome")

    def ask_username(self, prompt="Enter your username:"):
        """Ask for a name until it is valid. Returns None if the user cancels."""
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
        target = self.to_entry.get().strip()
        # טקסט שהודבק יכול להכיל ירידות שורה, והן מסמנות סוף הודעה
        message = " ".join(self.msg_entry.get().split())
        if not message:
            return
        if not target or ":" in target:
            self.add_message("note", "", "Write one username in the To field.")
            self.to_entry.focus_set()
            return
        try:
            # הפורמט שהשרת מצפה לו
            self.send_line(f"{target}:{message}")
        except OSError as e:
            messagebox.showerror("Error", f"Failed to send: {e}")
            return
        self.add_message("sent", target, message)
        self.msg_entry.delete(0, tk.END)

    def receive_msg(self):
        while True:
            try:
                message = self.reader.readline()
            except OSError:
                message = ""
            # הודעה ריקה אומרת שהחיבור נסגר
            if not message:
                self.root.after(0, self.connection_lost)
                break
            # את הממשק הגרפי מעדכנים רק מה-Thread הראשי, בעזרת after
            self.root.after(0, self.show_message, message.rstrip("\n"))

    def show_message(self, message):
        """Show text that arrived from the server: a user's message or a server notice."""
        if message.startswith(INCOMING_PREFIX) and ":" in message:
            sender, text = message[len(INCOMING_PREFIX):].split(":", 1)
            self.add_message("received", sender, text.strip())
        else:
            self.add_message("note", "", message)

    def add_message(self, kind, name, text):
        """kind is "sent", "received" or "note" (a line from the system)."""
        self.messages.append((kind, name, text))
        self.draw_message(kind, name, text)
        self.scroll_to_end()

    def redraw_messages(self):
        """Draw everything again, so the bubbles fit the window after it is resized."""
        self.chat_area.delete(tk.ALL)
        self.next_y = self.margin
        for message in self.messages:
            self.draw_message(*message)
        self.scroll_to_end()

    def scroll_to_end(self):
        height = max(self.next_y, self.chat_area.winfo_height())
        self.chat_area.configure(scrollregion=(0, 0, self.chat_area.winfo_width(), height))
        self.chat_area.yview_moveto(1)

    def draw_message(self, kind, name, text):
        canvas = self.chat_area
        width = canvas.winfo_width()

        if kind == "note":
            note = canvas.create_text(width / 2, self.next_y, text=text, font=self.font_for(text, 14, "italic"), fill=MUTED_TEXT,
                                      anchor=tk.N, justify=tk.CENTER, width=width - 2 * self.margin)
            self.next_y = canvas.bbox(note)[3] + self.px(14)
            return

        # הודעות שנשלחו מוצמדות לימין, והודעות שהתקבלו לשמאל
        sent = kind == "sent"
        title = f"To {name}" if sent else name
        label = canvas.create_text(width - self.margin if sent else self.margin, self.next_y,
                                   text=title, font=self.font_for(title, 14), fill=MUTED_TEXT,
                                   anchor=tk.NE if sent else tk.NW)
        top = canvas.bbox(label)[3] + self.px(3)

        text_font = self.font_for(text, 16)
        text_width = int(width * 0.65)
        justify = tk.LEFT
        if reads_right_to_left(text):
            text = self.wrap_right_to_left(text, text_font, text_width)
            justify = tk.RIGHT
        body = canvas.create_text(self.margin + self.padding, top + self.px(8), text=text, font=text_font, fill=TEXT,
                                  anchor=tk.NW, justify=justify, width=text_width)
        left, _, right, bottom = canvas.bbox(body)
        if sent:
            shift = width - self.margin - self.padding - right
            canvas.move(body, shift, 0)
            left, right = left + shift, right + shift

        bubble = self.draw_bubble(left - self.padding, top, right + self.padding, bottom + self.px(8),
                                  fill=SENT_BUBBLE if sent else WHITE)
        canvas.tag_lower(bubble, body)
        self.next_y = bottom + self.px(20)

    def wrap_right_to_left(self, text, text_font, width):
        """Split the text into lines and mark each one, because each line is drawn separately."""
        measure = tkfont.Font(root=self.root, font=text_font).measure
        lines = [""]
        for word in text.split():
            longer = f"{lines[-1]} {word}".strip()
            if not lines[-1] or measure(RTL_START + longer + RTL_END) <= width:
                lines[-1] = longer
            else:
                lines.append(word)
        return "\n".join(RTL_START + line + RTL_END for line in lines)

    def draw_bubble(self, x1, y1, x2, y2, fill):
        """Draw a rectangle with rounded corners."""
        r = self.px(12)
        # נקודה כפולה שומרת על צלע ישרה, ונקודה בודדת בפינה מתעגלת
        points = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
                  x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
                  x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
                  x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
        return self.chat_area.create_polygon(points, smooth=True, fill=fill, outline=BORDER)

    def connection_lost(self):
        self.show_message("[SYSTEM] Connection to server lost.")
        self.to_entry.configure(state='disabled')
        self.msg_entry.configure(state='disabled')
        self.send_button.configure(state='disabled')

if __name__ == "__main__":
    ChatClientGUI()