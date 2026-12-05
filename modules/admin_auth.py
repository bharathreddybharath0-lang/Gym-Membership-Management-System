
import tkinter as tk
from tkinter import messagebox
import hashlib
import hmac
import secrets

from database import create_connection
from modules.activity_logger import set_current_admin, log_activity


BG_COLOR = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"


class AdminAuthWindow:
    """Administrator account setup and login."""

    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success

        self.root.title("Gym Membership System - Admin Login")
        self.root.geometry("500x560")
        self.root.minsize(420, 500)
        self.root.configure(bg=BG_COLOR)

        self.username_entry = None
        self.password_entry = None
        self.confirm_entry = None

        self.create_admin_table()
        self.show_correct_screen()

    def create_admin_table(self):
        conn = create_connection()

        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS admin_users (
                    admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def has_admin_account(self):
        conn = create_connection()

        try:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM admin_users"
            )
            return cursor.fetchone()[0] > 0
        finally:
            conn.close()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_correct_screen(self):
        if self.has_admin_account():
            self.show_login_screen()
        else:
            self.show_setup_screen()

    def make_card(self, heading, subtitle):
        self.clear_window()

        outer = tk.Frame(self.root, bg=BG_COLOR)
        outer.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=30
        )

        tk.Label(
            outer,
            text="FITNESS PRO",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR,
            fg=NAVY
        ).pack(pady=(15, 5))

        tk.Label(
            outer,
            text=heading,
            font=("Arial", 17, "bold"),
            bg=BG_COLOR,
            fg=TEXT
        ).pack(pady=(18, 5))

        tk.Label(
            outer,
            text=subtitle,
            font=("Arial", 9),
            bg=BG_COLOR,
            fg="#64748B",
            wraplength=380
        ).pack(pady=(0, 18))

        card = tk.Frame(
            outer,
            bg=WHITE,
            highlightbackground="#DCE3ED",
            highlightthickness=1
        )
        card.pack(fill="x", pady=5, ipady=12)

        return card

    def add_field(self, parent, label, show=None):
        tk.Label(
            parent,
            text=label,
            font=("Arial", 10, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(
            anchor="w",
            padx=25,
            pady=(12, 5)
        )

        entry = tk.Entry(
            parent,
            font=("Arial", 11),
            relief="solid",
            bd=1,
            show=show
        )

        entry.pack(
            fill="x",
            padx=25,
            ipady=8
        )

        return entry

    def add_primary_button(self, parent, label, command):
        tk.Button(
            parent,
            text=label,
            command=command,
            bg=BLUE,
            fg=WHITE,
            activebackground="#1D4ED8",
            activeforeground=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            pady=10
        ).pack(
            fill="x",
            padx=25,
            pady=22
        )

    def show_setup_screen(self):
        card = self.make_card(
            "Create Administrator",
            "Create an administrator account to protect the gym system."
        )

        self.username_entry = self.add_field(
            card, "Admin Username"
        )

        self.password_entry = self.add_field(
            card, "Password", show="*"
        )

        self.confirm_entry = self.add_field(
            card, "Confirm Password", show="*"
        )

        self.add_primary_button(
            card,
            "Create Admin Account",
            self.create_admin_account
        )

        tk.Label(
            self.root,
            text="Use at least 8 characters for your password.",
            font=("Arial", 9),
            bg=BG_COLOR,
            fg="#64748B"
        ).pack(pady=(0, 15))

        self.username_entry.focus_set()

    def show_login_screen(self):
        card = self.make_card(
            "Administrator Login",
            "Sign in with your administrator username and password."
        )

        self.username_entry = self.add_field(
            card, "Username"
        )

        self.password_entry = self.add_field(
            card, "Password", show="*"
        )

        self.add_primary_button(
            card,
            "Login",
            self.verify_login
        )

        tk.Label(
            self.root,
            text="Only authorized administrators can access this application.",
            font=("Arial", 9),
            bg=BG_COLOR,
            fg="#64748B",
            wraplength=380
        ).pack(pady=10)

        self.password_entry.bind(
            "<Return>",
            lambda event: self.verify_login()
        )

        self.username_entry.focus_set()

    @staticmethod
    def hash_password(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            200000
        ).hex()

    def create_admin_account(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not username or not password or not confirm:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields.",
                parent=self.root
            )
            return

        if len(username) < 3:
            messagebox.showwarning(
                "Invalid Username",
                "Username must contain at least 3 characters.",
                parent=self.root
            )
            return

        if len(password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters.",
                parent=self.root
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Password Mismatch",
                "The password and confirmation do not match.",
                parent=self.root
            )
            return

        salt = secrets.token_bytes(16)
        password_hash = self.hash_password(
            password, salt
        )

        conn = create_connection()

        try:
            conn.execute("""
                INSERT INTO admin_users
                    (username, password_hash, salt)
                VALUES (?, ?, ?)
            """, (
                username,
                password_hash,
                salt.hex()
            ))

            conn.commit()

        except Exception as error:
            messagebox.showerror(
                "Account Creation Error",
                f"Unable to create administrator account:\n{error}",
                parent=self.root
            )
            return

        finally:
            conn.close()

        messagebox.showinfo(
            "Account Created",
            "Administrator account created successfully. Please log in.",
            parent=self.root
        )

        self.show_login_screen()

    def verify_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Enter your username and password.",
                parent=self.root
            )
            return

        conn = create_connection()

        try:
            cursor = conn.execute("""
                SELECT password_hash, salt
                FROM admin_users
                WHERE username = ?
            """, (username,))

            record = cursor.fetchone()

        finally:
            conn.close()

        if record:
            stored_hash, salt_hex = record

            entered_hash = self.hash_password(
                password,
                bytes.fromhex(salt_hex)
            )

            if hmac.compare_digest(
                stored_hash,
                entered_hash
            ):
                # Set current administrator
                set_current_admin(username)

                # Record successful login
                log_activity(
                    "LOGIN",
                    "Authentication",
                    f"Administrator {username} logged in successfully"
                )

                # Open dashboard
                self.on_success(username)
                return

        # Record unsuccessful login attempt.
        # Never store the entered password.
        # Reset the logger identity to avoid attributing
        # this attempt to a previous administrator.
        set_current_admin("System")

        log_activity(
            "FAILED_LOGIN",
            "Authentication",
            f"Failed login attempt for username: {username}"
        )

        messagebox.showerror(
            "Login Failed",
            "Incorrect username or password.",
            parent=self.root
        )

        self.password_entry.delete(0, tk.END)
        self.password_entry.focus_set()
