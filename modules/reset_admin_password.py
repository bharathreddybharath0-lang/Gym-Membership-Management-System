
import hashlib
import secrets
import getpass

from database import create_connection

username = "Bharath"

password = getpass.getpass("Enter new admin password: ")
confirm = getpass.getpass("Confirm new password: ")

if len(password) < 8:
    print("Password must contain at least 8 characters.")
elif password != confirm:
    print("Passwords do not match.")
else:
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    ).hex()

    conn = create_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE admin_users
            SET password_hash = ?, salt = ?
            WHERE username = ?
        """, (password_hash, salt.hex(), username))

        conn.commit()

        if cursor.rowcount > 0:
            print("Admin password reset successfully!")
        else:
            print("Admin username not found.")

    finally:
        conn.close()
