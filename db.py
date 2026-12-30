import sqlite3

DB_PATH = "support.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'student');
CREATE TABLE IF NOT EXISTS faqs(id INTEGER PRIMARY KEY, category TEXT NOT NULL,
  question TEXT NOT NULL, answer TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
  question TEXT NOT NULL, answer TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS unanswered(id INTEGER PRIMARY KEY, question TEXT UNIQUE NOT NULL);
"""

SAMPLES = [
    ("Admissions", "What documents are needed for admission?", "SAMPLE: Marksheets, transfer certificate, ID proof and photographs."),
    ("Fees", "How can I pay my fees?", "SAMPLE: Fees can be paid online or at the accounts office."),
    ("Exams", "Where is the exam timetable published?", "SAMPLE: On the college notice board and website."),
    ("Attendance", "What is the minimum attendance required?", "SAMPLE: 75% attendance is required to sit for exams."),
    ("Library", "How many books can I borrow?", "SAMPLE: Up to 3 books for 14 days."),
]


def query(sql, args=()):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def init_db():
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)
    con.close()
    if not query("SELECT 1 FROM faqs LIMIT 1"):
        for row in SAMPLES:
            query("INSERT INTO faqs(category,question,answer) VALUES(?,?,?)", row)
