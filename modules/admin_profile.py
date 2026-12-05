import tkinter as tk
from tkinter import messagebox
import hashlib
import hmac
import secrets

from database import create_connection


BG_COLOR = "#F4F6FA"
WHITE = "#FFFFFF"
NAVY = "#172554"
BLUE = "#2563EB"
TEXT_COLOR = "#1E293B"


class AdminProfileWindow:
    """Allows the signed-in administrator to update account details."""

    def __init__(self, parent, current_username, on_updated=None):
        self.parent = parent
        self.current_username = current_username
        self.on_updated = on_updated

        self.window = tk.Toplevel(parent)
        self.window.title("Administrator Profile")
        self.window.geometry("520x570")
        self.window.resizable(False, False)
        self.window.configure(bg=BG_COLOR)
        self.window.transient(parent)
        self.window.grab_set()

        self.create_interface()

    @staticmethod
    def hash_password(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            200000
        ).hex()

    def create_interface(self):
        tk.Label(
            self.window,
            text="ADMIN PROFILE",
            font=("Arial", 21, "bold"),
            bg=BG_COLOR,
            fg=NAVY
        ).pack(pady=(22, 5))

        tk.Label(
            self.window,
            text="View and update your administrator account",
            font=("Arial", 9),
            bg=BG_COLOR,
            fg="#64748B"
        ).pack(pady=(0, 16))

        card = tk.Frame(
            self.window,
            bg=WHITE,
            highlightbackground="#DCE3ED",
            highlightthickness=1
        )
        card.pack(fill="both", expand=True, padx=25, pady=(0, 18))

        self.username_entry = self.add_field(
            card, "Admin Username", self.current_username
        )
        self.current_password_entry = self.add_field(
            card, "Current Password", show="*"
        )
        self.new_password_entry = self.add_field(
            card, "New Password (leave blank to keep current)", show="*"
        )
        self.confirm_password_entry = self.add_field(
            card, "Confirm New Password", show="*"
        )

        tk.Label(
            card,
            text="Your current password is required to save any changes.",
            font=("Arial", 8),
            bg=WHITE,
            fg="#64748B",
            wraplength=420
        ).pack(anchor="w", padx=22, pady=(12, 0))

        buttons = tk.Frame(card, bg=WHITE)
        buttons.pack(fill="x", padx=22, pady=20)

        tk.Button(
            buttons,
            text="Save Changes",
            command=self.save_changes,
            bg=BLUE,
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        tk.Button(
            buttons,
            text="Cancel",
            command=self.window.destroy,
            bg="#64748B",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            font=("Arial", 10),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        ).pack(side="left", expand=True, fill="x", padx=(5, 0))

    def add_field(self, parent, label, value="", show=None):
        tk.Label(
            parent,
            text=label,
            font=("Arial", 9, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(anchor="w", padx=22, pady=(13, 4))

        entry = tk.Entry(
            parent,
            font=("Arial", 10),
            relief="solid",
            bd=1,
            show=show
        )
        entry.pack(fill="x", padx=22, ipady=7)
        entry.insert(0, value)
        return entry

    def save_changes(self):
        new_username = self.username_entry.get().strip()
        current_password = self.current_password_entry.get()
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()

        if not new_username or not current_password:
            messagebox.showwarning(
                "Missing Information",
                "Enter a username and your current password.",
                parent=self.window
            )
            return

        if len(new_username) < 3:
            messagebox.showwarning(
                "Invalid Username",
                "Username must contain at least 3 characters.",
                parent=self.window
            )
            return

        if new_password and len(new_password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "New password must contain at least 8 characters.",
                parent=self.window
            )
            return

        if new_password != confirm_password:
            messagebox.showerror(
                "Password Mismatch",
                "The new password and confirmation do not match.",
                parent=self.window
            )
            return

        conn = create_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT admin_id, password_hash, salt
                FROM admin_users
                WHERE username = ?
            """, (self.current_username,))
            account = cursor.fetchone()

            if not account:
                messagebox.showerror(
                    "Account Not Found",
                    "The administrator account could not be found.",
                    parent=self.window
                )
                return

            admin_id, stored_hash, salt_hex = account
            entered_hash = self.hash_password(
                current_password,
                bytes.fromhex(salt_hex)
            )

            if not hmac.compare_digest(stored_hash, entered_hash):
                messagebox.showerror(
                    "Verification Failed",
                    "Your current password is incorrect.",
                    parent=self.window
                )
                self.current_password_entry.delete(0, tk.END)
                self.current_password_entry.focus_set()
                return

            if new_password:
                new_salt = secrets.token_bytes(16)
                new_hash = self.hash_password(new_password, new_salt)

                cursor.execute("""
                    UPDATE admin_users
                    SET username = ?, password_hash = ?, salt = ?
                    WHERE admin_id = ?
                """, (new_username, new_hash, new_salt.hex(), admin_id))
            else:
                cursor.execute("""
                    UPDATE admin_users
                    SET username = ?
                    WHERE admin_id = ?
                """, (new_username, admin_id))

            conn.commit()

        except Exception as error:
            messagebox.showerror(
                "Profile Update Error",
                f"Unable to update the profile:\n{error}",
                parent=self.window
            )
            return
        finally:
            conn.close()

        messagebox.showinfo(
            "Profile Updated",
            "Administrator profile updated successfully.",
            parent=self.window
        )

        if self.on_updated:
            self.on_updated(new_username)

        self.window.destroy()
