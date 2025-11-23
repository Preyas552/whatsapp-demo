import customtkinter as ctk
import tkinter as tk
from datetime import datetime
from client_core import ChatClientCore

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class LoginWindow(ctk.CTk):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.title("Login")
        self.geometry("400x300")
        self.resizable(False, False)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.frame = ctk.CTkFrame(self)
        self.frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        self.label = ctk.CTkLabel(self.frame, text="Welcome to Chat", font=("Roboto", 24))
        self.label.pack(pady=30)
        
        self.username_entry = ctk.CTkEntry(self.frame, placeholder_text="Enter Username")
        self.username_entry.pack(pady=10, padx=20, fill="x")
        self.username_entry.bind("<Return>", self.login)
        
        self.login_btn = ctk.CTkButton(self.frame, text="Connect", command=self.login)
        self.login_btn.pack(pady=20)
        
    def login(self, event=None):
        username = self.username_entry.get().strip()
        if username:
            self.destroy()
            self.on_login_success(username)

class ChatGUI(ctk.CTk):
    def __init__(self, host='127.0.0.1', port=5555):
        super().__init__()
        self.title("Modern Chat App")
        self.geometry("900x600")
        
        self.client = ChatClientCore(host=host, port=port)
        self.client.on_message_received = self.on_message
        self.client.on_user_list_updated = self.update_user_list
        self.client.on_connection_error = self.on_error
        
        self.setup_ui()
        self.update_time()
        
    def setup_ui(self):
        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar (Users)
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(2, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Chat App", font=("Roboto", 20, "bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=20)
        
        self.time_label = ctk.CTkLabel(self.sidebar, text="--:--:--", font=("Roboto", 14))
        self.time_label.grid(row=1, column=0, padx=20, pady=10)
        
        self.users_label = ctk.CTkLabel(self.sidebar, text="Online Users:", anchor="w")
        self.users_label.grid(row=2, column=0, padx=20, pady=(10, 0), sticky="nw")
        
        self.user_list_frame = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent")
        self.user_list_frame.grid(row=3, column=0, padx=10, pady=10, sticky="nsew")
        
        # Main Chat Area
        self.chat_area = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.chat_area.grid(row=0, column=1, sticky="nsew")
        self.chat_area.grid_rowconfigure(0, weight=1)
        self.chat_area.grid_columnconfigure(0, weight=1)
        
        # Messages Scrollable
        self.messages_frame = ctk.CTkScrollableFrame(self.chat_area)
        self.messages_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        # Input Area
        self.input_frame = ctk.CTkFrame(self.chat_area, height=60)
        self.input_frame.grid(row=1, column=0, padx=20, pady=20, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.msg_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type a message...")
        self.msg_entry.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.msg_entry.bind("<Return>", self.send_message)
        
        self.send_btn = ctk.CTkButton(self.input_frame, text="Send", width=100, command=self.send_message)
        self.send_btn.grid(row=0, column=1, padx=10, pady=10)
        
    def start(self):
        login = LoginWindow(self.connect_to_server)
        login.mainloop()
        
    def connect_to_server(self, username):
        if self.client.connect(username):
            self.mainloop()
        else:
            print("Failed to connect")
            
    def send_message(self, event=None):
        text = self.msg_entry.get().strip()
        if text:
            self.client.send_message(text)
            self.msg_entry.delete(0, "end")
            
    def on_message(self, message):
        username = message.get('username', 'Unknown')
        text = message.get('text', '')
        timestamp = message.get('timestamp', '')
        
        is_me = username == self.client.username
        
        # Create message bubble
        bubble_color = "#1f6aa5" if is_me else "#2b2b2b"
        align = "e" if is_me else "w"
        
        msg_frame = ctk.CTkFrame(self.messages_frame, fg_color="transparent")
        msg_frame.pack(fill="x", pady=5)
        
        bubble = ctk.CTkFrame(msg_frame, fg_color=bubble_color, corner_radius=15)
        bubble.pack(side="right" if is_me else "left", padx=10, anchor=align)
        
        # Content
        header = f"{username} • {timestamp}"
        ctk.CTkLabel(bubble, text=header, font=("Arial", 10), text_color="gray80").pack(padx=10, pady=(5,0), anchor="w")
        ctk.CTkLabel(bubble, text=text, font=("Arial", 14), wraplength=400, justify="left").pack(padx=10, pady=(0,5), anchor="w")
        
        # Auto scroll
        self.messages_frame._parent_canvas.yview_moveto(1.0)
        
    def update_user_list(self, users):
        # Clear existing
        for widget in self.user_list_frame.winfo_children():
            widget.destroy()
            
        for user in users:
            is_me = " (You)" if user == self.client.username else ""
            ctk.CTkLabel(self.user_list_frame, text=f"• {user}{is_me}", anchor="w").pack(fill="x", pady=2)
            
    def update_time(self):
        if self.client.running:
            synced_time = datetime.fromtimestamp(self.client.get_synced_time() / 1000)
            self.time_label.configure(text=synced_time.strftime('%H:%M:%S'))
        self.after(1000, self.update_time)
        
    def on_error(self, error_msg):
        print(f"Error: {error_msg}")

if __name__ == "__main__":
    app = ChatGUI()
    app.start()
