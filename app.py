import sqlite3
import os
from flask import Flask, request, session
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-key")
app.config["DATABASE"] = "bookstack.db"

def get_db():
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    conn = get_db()
    user = conn.execute(
        "SELECT id, username, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return user

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
def books():
    q = request.args.get("q", "")
    pattern = f"%{q}%"
    conn = get_db()
    rows = conn.execute(
        """
        SELECT books.*,
            (SELECT COUNT(*) FROM copies
             WHERE copies.book_id = books.id AND copies.status = 'available'
            ) AS available_copies
        FROM books
        WHERE title LIKE ? OR author LIKE ?
        """,
        (pattern, pattern)
    ).fetchall()
    conn.close()
    return {"books": [dict(row) for row in rows]}


@app.get("/books/<int:book_id>")
def get_book(book_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    available = conn.execute(
        "SELECT COUNT(*) FROM copies WHERE book_id = ? AND status = 'available'",
        (book_id,)
).fetchone()[0]
    conn.close()
    if row is None:
        return {"error": "Book not found"}, 404
    book = dict(row)
    book["available_copies"] = available
    return book

@app.post("/copies/<int:copy_id>/borrow")
def borrow_copy(copy_id):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    borrower = user["username"]

    conn = get_db()
    copy = conn.execute(
        "SELECT * FROM copies WHERE id = ?", (copy_id,)
    ).fetchone()
    if copy is None:
        conn.close()
        return {"error": "Copy not found"}, 404
    if copy["status"] != "available":
        conn.close()
        return {"error": "Copy is not available"}, 400

    today = date.today()
    due = today + timedelta(days=14)
    conn.execute(
        "INSERT INTO borrowings (copy_id, borrower_name, borrow_date, due_date) VALUES (?, ?, ?, ?)",
        (copy_id, borrower, today.isoformat(), due.isoformat())
    )
    conn.execute(
        "UPDATE copies SET status = 'borrowed' WHERE id = ?", (copy_id,)
    )
    conn.commit()
    conn.close()
    return {"message": "Borrowed", "due_date": due.isoformat()}

@app.post("/copies/<int:copy_id>/return")
def return_copy(copy_id):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can return copies"}, 403
    data = request.get_json(silent=True) or {}
    new_status = "damaged" if data.get("damaged") else "available"

    conn = get_db()
    borrowing = conn.execute(
        "SELECT * FROM borrowings WHERE copy_id = ? AND return_date IS NULL",
        (copy_id,)
    ).fetchone()
    if borrowing is None:
        conn.close()
        return {"error": "This copy is not currently borrowed"}, 400

    conn.execute(
        "UPDATE borrowings SET return_date = ? WHERE id = ?",
        (date.today().isoformat(), borrowing["id"])
    )
    conn.execute(
        "UPDATE copies SET status = ? WHERE id = ?", (new_status,copy_id)
    )
    conn.commit()
    conn.close()
    return {"message": "Returned", "status": new_status}

@app.get("/borrowers/<borrower_name>/current")
def current_borrowings(borrower_name):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff" and user["username"] != borrower_name:
        return {"error": "You can only view your own borrowings"}, 403
    conn = get_db()
    rows = conn.execute(
        """
        SELECT books.title, copies.serial_number, borrowings.due_date
        FROM borrowings
        JOIN copies ON borrowings.copy_id = copies.id
        JOIN books ON copies.book_id = books.id
        WHERE borrowings.borrower_name = ? AND borrowings.return_date IS NULL
        """,
        (borrower_name,)
    ).fetchall()
    conn.close()
    return {"borrowings": [dict(row) for row in rows]}

@app.get("/borrowers/<borrower_name>/history")
def borrowing_history(borrower_name):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff" and user["username"] != borrower_name:
        return {"error": "Only staff can view borrowing history"}, 403
    conn = get_db()
    rows = conn.execute(
        """
        SELECT books.title, copies.serial_number, borrowings.return_date
        FROM borrowings
        JOIN copies ON borrowings.copy_id = copies.id
        JOIN books ON copies.book_id = books.id
        WHERE borrowings.borrower_name = ? AND borrowings.return_date IS NOT NULL
        """,
        (borrower_name,)
    ).fetchall()
    conn.close()
    return {"history": [dict(row) for row in rows]}
    
@app.post("/books")
def add_book():
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can add books"}, 403
    data = request.get_json()
    title = data.get("title")
    author = data.get("author")
    isbn = data.get("isbn")
    if not title or not author:
        return {"error": "title and author are required"}, 400
    
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO books (title, author, isbn) VALUES (?, ?, ?)",
            (title, author, isbn)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Book with this ISBN already exists"}, 409
    conn.close()
    return {"message": "Book added"}, 201

@app.post("/books/<int:book_id>/copies")
def add_copy(book_id):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can add copies"}, 403
    data = request.get_json()
    serial_number = data.get("serial_number")
    if not serial_number:
        return {"error": "Serial number is required"}, 400

    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        conn.close()
        return {"error": "Book not found"}, 404
    try:
        conn.execute(
            "INSERT INTO copies (serial_number, book_id) VALUES (?, ?)",
            (serial_number, book_id)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Copy with this serial number already exists"}, 409
    conn.close()
    return {"message": "Copy added"}, 201

@app.get("/borrowings")
def all_borrowings():
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can view all borrowings"}, 403
    conn = get_db()
    rows = conn.execute(
        """
        SELECT books.title, copies.serial_number, borrowings.due_date, borrowings.borrower_name
        FROM borrowings
        JOIN copies ON borrowings.copy_id = copies.id
        JOIN books ON copies.book_id = books.id
        WHERE borrowings.return_date IS NULL
        Order BY borrowings.due_date
        """,
    ).fetchall()
    conn.close()
    return {"borrowings": [dict(row) for row in rows]}

@app.get("/borrowings/overdue")
def overdue_borrowings():
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can view overdue borrowings"}, 403
    conn = get_db()
    rows = conn.execute(
        """
        SELECT books.title, copies.serial_number, borrowings.due_date, borrowings.borrower_name
        FROM borrowings
        JOIN copies ON borrowings.copy_id = copies.id
        JOIN books ON copies.book_id = books.id
        WHERE borrowings.return_date IS NULL AND borrowings.due_date < ?
        Order BY borrowings.due_date
        """,
        (date.today().isoformat(),)
    ).fetchall()
    conn.close()
    return {"borrowings": [dict(row) for row in rows]}

@app.put("/books/<int:book_id>")
def edit_book(book_id):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can edit books"}, 403

    data = request.get_json()
    title = data.get("title")
    author = data.get("author")
    isbn = data.get("isbn")

    if not title or not author:
        return {"error": "title and author are required"}, 400

    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        conn.close()
        return {"error": "Book not found"}, 404

    try:
        conn.execute(
            "UPDATE books SET title = ?, author = ?, isbn = ? WHERE id = ?",
            (title, author, isbn, book_id)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Book with this ISBN already exists"}, 409
    conn.close()
    return {"message": "Book updated"}, 200

@app.post("/register")
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return {"error": "username and password are required"}, 400
    password_hash = generate_password_hash(password)
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Username already exists"}, 409
    conn.close()
    return {"message": "User registered"}, 201

@app.post("/login")
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return {"error": "username and password are required"}, 400
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    if user is None or not check_password_hash(user["password_hash"], password):
        return {"error": "Wrong username or password"}, 401
    session["user_id"] = user["id"]
    return {"message": "Logged in", "role": user["role"]}

@app.get("/me")
def me():
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    return {"username": user["username"], "role": user["role"]}

@app.post("/logout")
def logout():
    session.clear()
    return {"message": "Logged out"}

@app.delete("/books/<int:book_id>")
def delete_book(book_id):
    user = current_user()
    if user is None:
        return {"error": "Please log in first"}, 401
    if user["role"] != "staff":
        return {"error": "Only staff can delete books"}, 403
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        conn.close()
        return {"error": "Book not found"}, 404
    try:
        conn.execute(
            "DELETE FROM books WHERE id = ?", (book_id,)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return {"error": "Cannot delete book with existing copies"}, 409
    conn.close()
    return {"message": "Book deleted"}