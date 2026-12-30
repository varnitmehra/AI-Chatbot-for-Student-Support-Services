
import sqlite3
from pathlib import Path


# Always use the database located in the project directory.
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "support.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'student'
);

CREATE TABLE IF NOT EXISTS faqs (
    id INTEGER PRIMARY KEY,
    category TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS unanswered (
    id INTEGER PRIMARY KEY,
    question TEXT UNIQUE NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chats_user_id
ON chats(user_id);

CREATE INDEX IF NOT EXISTS idx_chats_created_at
ON chats(created_at);
"""


SAMPLES = [
    (
        "Admissions",
        "What documents are needed for admission?",
        "SAMPLE: Marksheets, transfer certificate, ID proof and photographs."
    ),
    (
        "Fees",
        "How can I pay my fees?",
        "SAMPLE: Fees can be paid online or at the accounts office."
    ),
    (
        "Exams",
        "Where is the exam timetable published?",
        "SAMPLE: On the college notice board and website."
    ),
    (
        "Attendance",
        "What is the minimum attendance required?",
        "SAMPLE: 75% attendance is required to sit for exams."
    ),
    (
        "Library",
        "How many books can I borrow?",
        "SAMPLE: Up to 3 books for 14 days."
    ),
]


def get_connection():
    """Create and return a configured database connection."""

    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row

    return con


def query(sql, args=()):
    """Execute a SQL query and return its results."""

    con = get_connection()

    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def init_db():
    """Initialize database tables, indexes and sample FAQs."""

    con = get_connection()

    try:
        with con:
            con.executescript(SCHEMA)

            faq_exists = con.execute(
                "SELECT 1 FROM faqs LIMIT 1"
            ).fetchone()

            if faq_exists is None:
                con.executemany(
                    """
                    INSERT INTO faqs(category, question, answer)
                    VALUES (?, ?, ?)
                    """,
                    SAMPLES
                )

    finally:
        con.close()
