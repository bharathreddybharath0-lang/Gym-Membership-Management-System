"""Database backup and restore window for Gym Membership Tracker."""

import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from database import create_connection

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKUP_DIR = PROJECT_ROOT / "backups"


def get_database_path():
    """Find the exact database file used by the application's connection."""
    connection = create_connection()
    try:
        rows = connection.execute("PRAGMA database_list").fetchall()
        for row in rows:
            # PRAGMA database_list returns: sequence, database name, file path.
            if row[1] == "main" and row[2]:
                return Path(row[2]).resolve()
        raise RuntimeError(
            "Could not determine the SQLite database file. "
            "Check the create_connection() function in database.py."
        )
    finally:
        connection.close()


class DatabaseBackupWindow:
    """Create, restore, browse and delete SQLite database backups."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Database Backup & Restore")
        self.window.geometry("950x620")
        self.window.minsize(780, 480)
        self.window.configure(bg="#F4F6FA")
        self.window.transient(parent)

        BACKUP_DIR.mkdir(parents=True, exist_ok=True)

        self.create_interface()
        self.load_backups()

    def create_interface(self):
        tk.Label(
            self.window,
            text="Database Backup & Restore",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA",
            fg="#172554"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self.window,
            text="Protect gym records by creating backups and restoring them when needed.",
            font=("Arial", 10),
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(anchor="w", padx=25, pady=(0, 18))

        info = tk.Frame(self.window, bg="white", highlightbackground="#DCE3ED",
                        highlightthickness=1)
        info.pack(fill="x", padx=25, pady=(0, 15))

        tk.Label(
            info,
            text="Database: Active SQLite database (detected automatically)",
            font=("Arial", 9),
            bg="white",
            fg="#334155",
            anchor="w",
            wraplength=850
        ).pack(fill="x", padx=15, pady=12)

        actions = tk.Frame(self.window, bg="#F4F6FA")
        actions.pack(fill="x", padx=25, pady=5)

        tk.Button(
            actions, text="Create Backup", command=self.create_backup,
            bg="#059669", fg="white", font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2", padx=14, pady=9
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            actions, text="Restore Selected Backup", command=self.restore_backup,
            bg="#2563EB", fg="white", font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2", padx=14, pady=9
        ).pack(side="left", padx=8)

        tk.Button(
            actions, text="Import Backup", command=self.import_backup,
            bg="#7C3AED", fg="white", font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2", padx=14, pady=9
        ).pack(side="left", padx=8)

        tk.Button(
            actions, text="Delete Selected", command=self.delete_backup,
            bg="#DC2626", fg="white", font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2", padx=14, pady=9
        ).pack(side="left", padx=8)

        history = tk.LabelFrame(
            self.window, text="Available Backups",
            font=("Arial", 11, "bold"), bg="#F4F6FA",
            fg="#172554", padx=10, pady=10
        )
        history.pack(fill="both", expand=True, padx=25, pady=15)

        columns = ("filename", "size", "created")
        self.table = ttk.Treeview(history, columns=columns, show="headings")
        self.table.heading("filename", text="Backup File")
        self.table.heading("size", text="Size")
        self.table.heading("created", text="Date & Time")
        self.table.column("filename", width=480, anchor="w")
        self.table.column("size", width=120, anchor="center")
        self.table.column("created", width=220, anchor="center")

        vertical = ttk.Scrollbar(history, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=vertical.set)
        self.table.pack(side="left", fill="both", expand=True)
        vertical.pack(side="right", fill="y")

        bottom = tk.Frame(self.window, bg="#F4F6FA")
        bottom.pack(fill="x", padx=25, pady=(0, 15))

        self.status_label = tk.Label(
            bottom, text="", bg="#F4F6FA", fg="#64748B",
            font=("Arial", 9)
        )
        self.status_label.pack(side="left")

        tk.Button(
            bottom, text="Refresh", command=self.load_backups,
            bg="#475569", fg="white", width=12, relief="flat",
            cursor="hand2", pady=7
        ).pack(side="right", padx=(8, 0))

        tk.Button(
            bottom, text="Close", command=self.window.destroy,
            bg="#64748B", fg="white", width=12, relief="flat",
            cursor="hand2", pady=7
        ).pack(side="right")

    def load_backups(self):
        for item in self.table.get_children():
            self.table.delete(item)

        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        backup_files = sorted(
            BACKUP_DIR.glob("*.db"),
            key=lambda path: path.stat().st_mtime,
            reverse=True
        )

        for path in backup_files:
            size_bytes = path.stat().st_size
            size_text = (
                f"{size_bytes / (1024 * 1024):.2f} MB"
                if size_bytes >= 1024 * 1024
                else f"{size_bytes / 1024:.1f} KB"
            )
            created = datetime.fromtimestamp(path.stat().st_mtime).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            self.table.insert("", "end", iid=str(path), values=(
                path.name, size_text, created
            ))

        self.status_label.config(text=f"{len(backup_files)} backup(s) available")

    def create_backup(self):
        try:
            database_path = get_database_path()
        except Exception as error:
            messagebox.showerror("Database Error", str(error), parent=self.window)
            return

        if not database_path.exists():
            messagebox.showerror(
                "Database Not Found",
                f"Could not find the database:\n{database_path}",
                parent=self.window
            )
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        destination = BACKUP_DIR / f"gym_tracker_backup_{timestamp}.db"

        try:
            # SQLite's backup API safely copies a live database.
            with sqlite3.connect(str(database_path)) as source_conn:
                with sqlite3.connect(str(destination)) as backup_conn:
                    source_conn.backup(backup_conn)

            self.check_database(destination)
            self.load_backups()
            messagebox.showinfo(
                "Backup Created",
                f"Database backup created successfully:\n{destination.name}",
                parent=self.window
            )
        except Exception as error:
            if destination.exists():
                destination.unlink()
            messagebox.showerror(
                "Backup Failed", str(error), parent=self.window
            )

    @staticmethod
    def check_database(path):
        with sqlite3.connect(str(path)) as conn:
            result = conn.execute("PRAGMA integrity_check").fetchone()
            if not result or result[0] != "ok":
                raise ValueError("The selected file is not a healthy SQLite database.")

            tables = {
                row[0] for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            required = {"members", "plans", "subscriptions"}
            if not required.issubset(tables):
                raise ValueError(
                    "This database does not contain the required gym tables."
                )

    def selected_backup_path(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Select Backup", "Please select a backup from the table.",
                parent=self.window
            )
            return None

        path = Path(selected[0])
        if path.parent.resolve() != BACKUP_DIR.resolve() or not path.is_file():
            messagebox.showerror(
                "Invalid Backup", "The selected backup file is not available.",
                parent=self.window
            )
            return None
        return path

    def restore_backup(self):
        backup_path = self.selected_backup_path()
        if backup_path is None:
            return

        try:
            self.check_database(backup_path)
        except Exception as error:
            messagebox.showerror(
                "Invalid Backup", str(error), parent=self.window
            )
            return

        answer = messagebox.askyesno(
            "Confirm Database Restore",
            "Restoring this backup will replace the current gym database.\n\n"
            "A safety backup of the current database will be created first.\n\n"
            "Close other Gym Management windows before continuing.\n\n"
            "Do you want to continue?",
            icon="warning",
            parent=self.window
        )
        if not answer:
            return

        safety_path = None
        try:
            database_path = get_database_path()
            if database_path.exists():
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safety_path = BACKUP_DIR / f"before_restore_{timestamp}.db"
                with sqlite3.connect(str(database_path)) as current_conn:
                    with sqlite3.connect(str(safety_path)) as safety_conn:
                        current_conn.backup(safety_conn)

            # Restore through SQLite's backup API rather than copying over an
            # open database file.
            with sqlite3.connect(str(backup_path)) as backup_conn:
                with sqlite3.connect(str(database_path)) as current_conn:
                    backup_conn.backup(current_conn)

            self.check_database(database_path)
            self.load_backups()
            messagebox.showinfo(
                "Restore Successful",
                "The database has been restored successfully.\n\n"
                "Close and reopen the Gym Management System to reload all data.",
                parent=self.window
            )
        except Exception as error:
            messagebox.showerror(
                "Restore Failed",
                f"Could not restore the selected backup:\n{error}\n\n"
                "If a safety backup was created, it is still available in the backups folder.",
                parent=self.window
            )

    def import_backup(self):
        selected_file = filedialog.askopenfilename(
            parent=self.window,
            title="Select SQLite Backup",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")]
        )
        if not selected_file:
            return

        source = Path(selected_file)
        try:
            self.check_database(source)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            destination = BACKUP_DIR / f"imported_backup_{timestamp}.db"
            shutil.copy2(source, destination)
            self.check_database(destination)
            self.load_backups()
            messagebox.showinfo(
                "Import Successful",
                f"Backup imported successfully:\n{destination.name}",
                parent=self.window
            )
        except Exception as error:
            messagebox.showerror(
                "Import Failed", str(error), parent=self.window
            )

    def delete_backup(self):
        backup_path = self.selected_backup_path()
        if backup_path is None:
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete this backup?\n\n{backup_path.name}",
            parent=self.window
        ):
            return

        try:
            backup_path.unlink()
            self.load_backups()
            messagebox.showinfo(
                "Backup Deleted", "The selected backup was deleted.",
                parent=self.window
            )
        except Exception as error:
            messagebox.showerror(
                "Delete Failed", str(error), parent=self.window
            )
