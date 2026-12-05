"""Activity logging utilities for Gym Membership Tracker."""

from datetime import datetime
from database import create_connection

_current_admin = "System"


def set_current_admin(username):
    """Set the username used for subsequent activity records."""
    global _current_admin
    _current_admin = (username or "System").strip() or "System"


def log_activity(action, module, description):
    """Save an activity without interrupting the main application if logging fails."""
    conn = None
    try:
        conn = create_connection()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_username TEXT NOT NULL,
                action TEXT NOT NULL,
                module TEXT NOT NULL,
                description TEXT NOT NULL,
                activity_time TEXT NOT NULL
            )
        """)
        conn.execute("""
            INSERT INTO activity_logs
                (admin_username, action, module, description, activity_time)
            VALUES (?, ?, ?, ?, ?)
        """, (
            _current_admin,
            str(action),
            str(module),
            str(description),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
    except Exception:
        # Activity logging must not break member/subscription management.
        pass
    finally:
        if conn is not None:
            conn.close()


def create_activity_table():
    """Create the activity table when the application starts."""
    conn = create_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_username TEXT NOT NULL,
                action TEXT NOT NULL,
                module TEXT NOT NULL,
                description TEXT NOT NULL,
                activity_time TEXT NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()
