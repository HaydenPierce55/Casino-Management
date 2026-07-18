import tkinter as tk
from tkinter import messagebox
import sqlite3

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Casino Login Portal")
        self.root.geometry("350x200")
        
        self.auth_data = {"username": None, "role": None, "balance": 0.0}
        
        tk.Label(self.root, text="Username:").grid(row=0, column=0, padx=10, pady=15, sticky="e")
        self.entry_user = tk.Entry(self.root, width=25)
        self.entry_user.grid(row=0, column=1, padx=10, pady=15)
        self.entry_user.focus()
        
        tk.Label(self.root, text="Password:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.entry_pass = tk.Entry(self.root, width=25, show="*")
        self.entry_pass.grid(row=1, column=1, padx=10, pady=10)
        
        btn_login = tk.Button(self.root, text="Login", width=12, command=self.handle_login)
        btn_login.grid(row=2, column=0, columnspan=2, pady=15)
        
        self.root.bind("<Return>", lambda event: self.handle_login())

    def verify_credentials(self, username, password):
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT PASSWORD, ROLE, BALANCE FROM USERS WHERE USERNAME = ?", (username,))
            row = cursor.fetchone()
            conn.close()
            
            if row and row[0] == password:
                return True, row[1], row[2] 
            return False, None, 0.0
        except sqlite3.OperationalError:
            messagebox.showerror("Database Error", "Casino_Data.db not found! Run Casino_DB.py first.")
            return False, None, 0.0

    def handle_login(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()
        
        success, role, balance = self.verify_credentials(user, pwd)
        
        if success:
            self.auth_data["username"] = user
            self.auth_data["role"] = role
            self.auth_data["balance"] = balance
            self.root.destroy() 
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password.")
            self.entry_pass.delete(0, tk.END)
            self.entry_pass.focus()

    def run(self):
        self.root.mainloop()
        return self.auth_data