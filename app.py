from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os
from datetime import date

app = Flask(__name__)
app.secret_key = "ssm-library-secret-123"

DB_PATH = os.path.join(os.path.dirname(__file__), "library.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            copies INTEGER DEFAULT 1,
             isbn TEXT,
            publisher TEXT,
            year TEXT,
            shelf TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            issue_date TEXT,
            due_date TEXT,
            return_date TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student'
        )
    """)
    conn.commit()
    conn.close()

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin login venum")
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper
FINE_PER_DAY = 5

def calculate_fine(due_date, return_date):
    due = date.fromisoformat(due_date)
    if return_date:
        end = date.fromisoformat(return_date)
    else:
        end = date.today()
    late_days = (end - due).days
    if late_days > 0:
        return late_days * FINE_PER_DAY
    return 0
@app.route("/")
def home():
    conn = get_db()
    total_books = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    total_students = conn.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'student'"
    ).fetchone()[0]
    total_issued = conn.execute("SELECT COUNT(*) FROM issues").fetchone()[0]
    not_returned = conn.execute(
        "SELECT COUNT(*) FROM issues WHERE return_date IS NULL"
    ).fetchone()[0]
    conn.close()

    return render_template("home.html",
                           total_books=total_books,
                           total_students=total_students,
                           total_issued=total_issued,
                           not_returned=not_returned)


@app.route("/books")
def books():
    q = request.args.get("q", "")
    like = f"%{q}%"

    conn = get_db()
    if q:
        all_books = conn.execute(
            """SELECT * FROM books
               WHERE title LIKE ? OR author LIKE ? OR category LIKE ?
                  OR isbn LIKE ? OR publisher LIKE ? OR year LIKE ? OR shelf LIKE ?""",
            (like, like, like, like, like, like, like)
        ).fetchall()
    else:
        all_books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return render_template("books.html", books=all_books, q=q)



@app.route("/add_book", methods=["POST"])
@admin_required
def add_book():
    title = request.form["title"]
    author = request.form["author"]
    category = request.form["category"]
    copies = request.form["copies"]
    isbn = request.form["isbn"]
    publisher = request.form["publisher"]
    year = request.form["year"]
    shelf = request.form["shelf"]

    conn = get_db()
    conn.execute(
        """INSERT INTO books
           (title, author, category, copies, isbn, publisher, year, shelf)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (title, author, category, copies, isbn, publisher, year, shelf)
    )
    conn.commit()
    conn.close()
    return redirect("/books")



@app.route("/issue")
@admin_required
def issue():
    q = request.args.get("q", "")
    like = f"%{q}%"

    conn = get_db()
    available_books = conn.execute(
        "SELECT * FROM books WHERE copies > 0"
    ).fetchall()
    issued_rows = conn.execute("""
        SELECT issues.id, issues.student_name, issues.issue_date,
               issues.due_date, issues.return_date,
               books.title, books.isbn
        FROM issues
        JOIN books ON issues.book_id = books.id
        WHERE issues.student_name LIKE ? OR books.title LIKE ?
           OR books.isbn LIKE ? OR CAST(issues.id AS TEXT) LIKE ?
        ORDER BY issues.id DESC
    """, (like, like, like, like)).fetchall()
    students = conn.execute(
        "SELECT name FROM users WHERE role = 'student' ORDER BY name"
    ).fetchall()
    conn.close()

    issued_list = []
    for r in issued_rows:
        item = dict(r)
        item["fine"] = calculate_fine(r["due_date"], r["return_date"])
        issued_list.append(item)

    return render_template("issue.html",
                           books=available_books,
                           issues=issued_list,
                           students=students,
                           q=q)


@app.route("/return_book/<int:issue_id>")
@admin_required
def return_book(issue_id):
    conn = get_db()
    row = conn.execute(
        "SELECT book_id, return_date FROM issues WHERE id = ?", (issue_id,)
    ).fetchone()

    if row and row["return_date"] is None:
        conn.execute(
            "UPDATE issues SET return_date = ? WHERE id = ?",
            (str(date.today()), issue_id)
        )
        conn.execute(
            "UPDATE books SET copies = copies + 1 WHERE id = ?", (row["book_id"],)
        )
        conn.commit()
    conn.close()
    return redirect("/issue")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])
        role = "student"

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, password, role)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            flash("Indha email already register aagiduchu")
            return redirect("/register")
        conn.close()
        flash("Register aagiduchu! Ippo login pannunga")
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect("/")
        flash("Email illa password thappu")
        return redirect("/login")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
@app.route("/my_books")
def my_books():
    if not session.get("user_id"):
        flash("Login pannunga")
        return redirect("/login")

    conn = get_db()
    rows = conn.execute("""
        SELECT issues.id, issues.issue_date, issues.due_date,
               issues.return_date, books.title
        FROM issues
        JOIN books ON issues.book_id = books.id
        WHERE LOWER(issues.student_name) = LOWER(?)
        ORDER BY issues.id DESC
    """, (session["name"],)).fetchall()
    conn.close()

    my_list = []
    for r in rows:
        item = dict(r)
        item["fine"] = calculate_fine(r["due_date"], r["return_date"])
        my_list.append(item)

    return render_template("my_books.html", issues=my_list)

@app.route("/contact")
def contact():
    return render_template("contact.html")

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)