
import sqlite3
import os

# Database file location
DB_PATH = os.path.join("database", "gym_tracker.db")


def create_connection():
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    """Create all required database tables."""

    conn = create_connection()
    cursor = conn.cursor()

    # 1. Members table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            emergency_contact TEXT,
            join_date TEXT NOT NULL
        )
    """)

    # 2. Plans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_name TEXT NOT NULL,
            duration_months INTEGER NOT NULL,
            fee REAL NOT NULL
        )
    """)

    # 3. Subscriptions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            sub_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            plan_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            active_status TEXT NOT NULL,
            FOREIGN KEY (member_id) REFERENCES members(member_id),
            FOREIGN KEY (plan_id) REFERENCES plans(plan_id)
        )
    """)

    # 4. Fitness logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fitness_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            weight REAL NOT NULL,
            bmi REAL NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (member_id) REFERENCES members(member_id)
        )
    """)

    # 5. Payment records (additive table; existing records are preserved)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sub_id INTEGER,
            member_id INTEGER NOT NULL,
            member_name TEXT NOT NULL,
            plan_name TEXT NOT NULL,
            total_fee REAL NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            payment_method TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            reference TEXT,
            notes TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sub_id) REFERENCES subscriptions(sub_id)
                ON DELETE SET NULL,
            FOREIGN KEY (member_id) REFERENCES members(member_id)
                ON DELETE RESTRICT
        )
    """)

    conn.commit()
    conn.close()

    print("Database and tables created successfully!")


if __name__ == "__main__":
    create_tables()
