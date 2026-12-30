from getpass import getpass

from werkzeug.security import generate_password_hash

from db import init_db, query

init_db()
email = input("Admin email: ").strip().lower()
password = getpass("Password (8+ characters, hidden while typing): ")
if "@" not in email or len(password) < 8:
    raise SystemExit("Invalid email or password too short.")
if query("SELECT 1 FROM users WHERE email=?", (email,)):
    raise SystemExit("That email is already registered. Use a different one.")
query("INSERT INTO users(name,email,password_hash,role) VALUES('Admin',?,?,'admin')",
      (email, generate_password_hash(password)))
print("Admin created.")
