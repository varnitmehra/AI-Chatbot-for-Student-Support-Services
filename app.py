
import os
import sqlite3
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask, abort, flash, g, redirect,
    render_template, request, session, url_for
)
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from chatbot import get_answer
from db import init_db, query


# -------------------------
# Application configuration
# -------------------------

load_dotenv()

app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    raise RuntimeError(
        "SECRET_KEY is missing. Please configure it in your .env file."
    )

app.config["SECRET_KEY"] = secret_key
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("FLASK_ENV") == "production"
)

CSRFProtect(app)

init_db()


# -------------------------
# User authentication
# -------------------------

@app.before_request
def load_user():
    user_id = session.get("user_id")

    if user_id:
        rows = query(
            "SELECT * FROM users WHERE id=?",
            (user_id,)
        )

        g.user = rows[0] if rows else None

        # Invalidate sessions when the user's password changes
        # or when their account no longer exists.
        if g.user and session.get("stamp") != g.user["password_hash"][-16:]:
            g.user = None
            session.clear()
    else:
        g.user = None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["role"] != "admin":
            abort(403)

        return view(*args, **kwargs)

    return wrapped


# -------------------------
# Helper functions
# -------------------------

def field(name, limit=1000):
    return request.form.get(name, "").strip()[:limit]


def search_term():
    return request.args.get("q", "").strip()[:100]


def count_rows(sql):
    rows = query(sql)
    return rows[0]["total"] if rows else 0


# -------------------------
# Student registration
# -------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = field("name", 80)
        email = field("email", 120).lower()
        password = request.form.get("password", "")

        if not name or "@" not in email or len(password) < 8:
            flash(
                "Enter your name, a valid email and a password of 8+ characters."
            )
        else:
            try:
                query(
                    """
                    INSERT INTO users(name, email, password_hash)
                    VALUES (?, ?, ?)
                    """,
                    (name, email, generate_password_hash(password))
                )

                flash("Account created. Please log in.")
                return redirect(url_for("login"))

            except sqlite3.IntegrityError:
                flash("That email is already registered.")

    return render_template("auth.html", register=True)


# -------------------------
# Login and logout
# -------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    login_as = "student"

    if request.method == "POST":
        if request.form.get("login_as") == "admin":
            login_as = "admin"

        rows = query(
            "SELECT * FROM users WHERE email=?",
            (field("email", 120).lower(),)
        )

        if rows and rows[0]["role"] == login_as and check_password_hash(
            rows[0]["password_hash"],
            request.form.get("password", "")
        ):
            session.clear()

            session["user_id"] = rows[0]["id"]
            session["stamp"] = rows[0]["password_hash"][-16:]

            if rows[0]["role"] == "admin":
                return redirect(url_for("admin"))

            return redirect(url_for("chat"))

        flash(f"Wrong email or password for {login_as} login.")

    return render_template(
        "auth.html",
        register=False,
        login_as=login_as
    )


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# -------------------------
# Student chatbot
# -------------------------

@app.route("/", methods=["GET", "POST"])
@login_required
def chat():
    uid = g.user["id"]

    if request.method == "POST":
        question = field("question", 500)

        if question:
            recent = query(
                """
                SELECT *
                FROM chats
                WHERE user_id=?
                ORDER BY id DESC
                LIMIT 3
                """,
                (uid,)
            )

            reply, missed = get_answer(
                question,
                query("SELECT * FROM faqs"),
                recent[::-1]
            )

            query(
                """
                INSERT INTO chats(user_id, question, answer)
                VALUES (?, ?, ?)
                """,
                (uid, question, reply)
            )

            if missed:
                query(
                    "INSERT OR IGNORE INTO unanswered(question) VALUES(?)",
                    (question,)
                )

        return redirect(url_for("chat"))

    chats = query(
        """
        SELECT *
        FROM chats
        WHERE user_id=?
        ORDER BY id
        """,
        (uid,)
    )

    return render_template("chat.html", chats=chats)


@app.post("/clear")
@login_required
def clear():
    query(
        "DELETE FROM chats WHERE user_id=?",
        (g.user["id"],)
    )

    flash("Your chat history has been cleared.")
    return redirect(url_for("chat"))


# -------------------------
# Admin dashboard
# -------------------------

@app.route("/admin")
@admin_required
def admin():
    stats = {
        "students": count_rows(
            "SELECT COUNT(*) AS total FROM users WHERE role='student'"
        ),
        "admins": count_rows(
            "SELECT COUNT(*) AS total FROM users WHERE role='admin'"
        ),
        "faqs": count_rows(
            "SELECT COUNT(*) AS total FROM faqs"
        ),
        "chats": count_rows(
            "SELECT COUNT(*) AS total FROM chats"
        ),
        "unanswered": count_rows(
            "SELECT COUNT(*) AS total FROM unanswered"
        )
    }

    faqs = query(
        "SELECT * FROM faqs ORDER BY category, id"
    )

    unanswered = query(
        "SELECT * FROM unanswered ORDER BY id DESC"
    )

    # Include user_id so the admin dashboard can generate
    # links to individual students' chat histories.
    recent_chats = query("""
        SELECT chats.id, chats.question, chats.answer,
               chats.created_at, users.id AS user_id,
               users.name, users.email
        FROM chats
        JOIN users ON users.id = chats.user_id
        ORDER BY chats.id DESC
        LIMIT 8
    """)

    return render_template(
        "admin.html",
        stats=stats,
        faqs=faqs,
        unanswered=unanswered,
        recent_chats=recent_chats
    )


# -------------------------
# Student directory
# -------------------------

@app.route("/admin/students")
@admin_required
def admin_students():
    q = search_term()

    if q:
        students = query("""
            SELECT id, name, email, role
            FROM users
            WHERE role='student'
              AND (name LIKE ? OR email LIKE ?)
            ORDER BY name
        """, (f"%{q}%", f"%{q}%"))

    else:
        students = query("""
            SELECT id, name, email, role
            FROM users
            WHERE role='student'
            ORDER BY name
        """)

    return render_template(
        "students.html",
        students=students,
        search=q
    )


# -------------------------
# Remove a student completely
# -------------------------

@app.post("/admin/students/<int:user_id>/delete")
@admin_required
def delete_student(user_id):
    rows = query(
        "SELECT name FROM users WHERE id=? AND role='student'",
        (user_id,)
    )

    if not rows:
        abort(404)

    query(
        "DELETE FROM chats WHERE user_id=?",
        (user_id,)
    )

    query(
        "DELETE FROM users WHERE id=? AND role='student'",
        (user_id,)
    )

    flash(
        f"{rows[0]['name']} and their chat history have been removed."
    )

    return redirect(url_for("admin_students"))


# -------------------------
# All student chat records
# -------------------------

@app.route("/admin/chats")
@admin_required
def admin_chats():
    q = search_term()

    if q:
        chats = query("""
            SELECT chats.id, chats.question, chats.answer,
                   chats.created_at, users.id AS user_id,
                   users.name, users.email
            FROM chats
            JOIN users ON users.id = chats.user_id
            WHERE users.name LIKE ?
               OR users.email LIKE ?
               OR chats.question LIKE ?
            ORDER BY chats.id DESC
        """, (f"%{q}%", f"%{q}%", f"%{q}%"))

    else:
        chats = query("""
            SELECT chats.id, chats.question, chats.answer,
                   chats.created_at, users.id AS user_id,
                   users.name, users.email
            FROM chats
            JOIN users ON users.id = chats.user_id
            ORDER BY chats.id DESC
            LIMIT 200
        """)

    return render_template(
        "chat_history.html",
        chats=chats,
        search=q
    )


# -------------------------
# Chat history of one student
# -------------------------

@app.route("/admin/students/<int:user_id>/chats")
@admin_required
def student_chats(user_id):
    students = query(
        """
        SELECT id, name, email
        FROM users
        WHERE id=? AND role='student'
        """,
        (user_id,)
    )

    if not students:
        abort(404)

    chats = query("""
        SELECT id, question, answer, created_at
        FROM chats
        WHERE user_id=?
        ORDER BY id DESC
    """, (user_id,))

    return render_template(
        "student_chats.html",
        student=students[0],
        chats=chats
    )


# -------------------------
# Add or edit FAQ
# -------------------------

@app.post("/admin/save")
@admin_required
def save_faq():
    values = (
        field("category", 60),
        field("question", 500),
        field("answer")
    )

    faq_id = field("faq_id", 20)
    pending_id = field("pending_id", 20)

    if not all(values):
        flash("Fill in category, question and answer.")

    else:
        if faq_id:
            query(
                """
                UPDATE faqs
                SET category=?, question=?, answer=?
                WHERE id=?
                """,
                values + (faq_id,)
            )

        else:
            query(
                """
                INSERT INTO faqs(category, question, answer)
                VALUES (?, ?, ?)
                """,
                values
            )

        if pending_id:
            query(
                "DELETE FROM unanswered WHERE id=?",
                (pending_id,)
            )

        flash("FAQ saved successfully.")

    return redirect(url_for("admin"))


# -------------------------
# Delete FAQ or unanswered question
# -------------------------

@app.post("/admin/delete/<any(faqs, unanswered):table>/<int:item_id>")
@admin_required
def delete(table, item_id):
    query(
        f"DELETE FROM {table} WHERE id=?",
        (item_id,)
    )

    flash("Deleted successfully.")
    return redirect(url_for("admin"))


# -------------------------
# CSRF error handling
# -------------------------

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    flash("Your page had expired. Please try again.")
    return redirect(url_for("login"))


# -------------------------
# Application entry point
# -------------------------

if __name__ == "__main__":
    app.run(
        debug=os.getenv("FLASK_DEBUG") == "1"
    )
