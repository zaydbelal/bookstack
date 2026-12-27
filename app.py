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