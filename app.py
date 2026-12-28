import sqlite3
from flask import Flask

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("bookstack.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
def books():
    conn = get_db()
    rows = conn.execute("SELECT * FROM books").fetchall()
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