
import re
import sqlite3
from getpass import getpass

from werkzeug.security import generate_password_hash

from db import init_db, query


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def valid_email(email):
    """Perform basic email format validation."""

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


# --------------------------------------------------
# CREATE ADMIN ACCOUNT
# --------------------------------------------------

def create_admin():

    print("\n========== ADMIN ACCOUNT CREATION ==========\n")

    try:
        # Initialize database tables if necessary.
        init_db()

        email = input("Admin email: ").strip().lower()

        if not valid_email(email):
            print("\nError: Please enter a valid email address.")
            return

        # Check whether the email already exists.
        existing_user = query(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        )

        if existing_user:
            print("\nError: This email is already registered.")
            print("Use a different email address.")
            return

        # Get password securely.
        password = getpass("Password (minimum 8 characters): ")

        if len(password) < 8:
            print("\nError: Password must contain at least 8 characters.")
            return

        confirm_password = getpass("Confirm password: ")

        if password != confirm_password:
            print("\nError: Passwords do not match.")
            return

        # Hash the password before storing it.
        password_hash = generate_password_hash(password)

        # Create administrator account.
        query(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            ("Admin", email, password_hash, "admin")
        )

        print("\n============================================")
        print("Admin account created successfully!")
        print("You can now log in using your admin credentials.")
        print("============================================\n")

    except sqlite3.Error:
        print("\nDatabase error: Unable to create the admin account.")
        print("Please check the database configuration.")

    except KeyboardInterrupt:
        print("\n\nAdmin account creation cancelled.")

    except Exception as error:
        print(
            f"\nUnexpected error: {type(error).__name__}"
        )


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    create_admin()
