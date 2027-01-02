import sqlite3
import pytest
from app import app


# ---------- Setup ----------

@pytest.fixture
def database(tmp_path):
    app.config["DATABASE"] = str(tmp_path / "test.db")
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.executescript(open("schema.sql").read())
    conn.executescript(open("seed.sql").read())
    conn.close()

@pytest.fixture
def client(database):
    return app.test_client()

@pytest.fixture
def student(database):
    client = app.test_client()
    client.post("/login", json={"username": "harshil", "password": "cricket123"})
    return client

@pytest.fixture
def staff(database):
    client = app.test_client()
    client.post("/login", json={"username": "librarian", "password": "books456"})
    return client


# ---------- Books ----------

def test_search_finds_book(client):
    response = client.get("/books?q=physics")
    assert response.status_code == 200
    assert response.json["books"][0]["title"] == "Engineering Physics"

def test_search_with_no_match_is_empty(client):
    response = client.get("/books?q=zzzz")
    assert response.status_code == 200
    assert response.json["books"] == []

def test_missing_book_gives_404(client):
    response = client.get("/books/999")
    assert response.status_code == 404

def test_staff_can_add_book(staff):
    response = staff.post("/books", json={"title": "New Book", "author": "Someone"})
    assert response.status_code == 201

def test_duplicate_isbn_is_refused(staff):
    response = staff.post("/books", json={
        "title": "Copycat", "author": "Someone", "isbn": "9780000000001"
    })
    assert response.status_code == 409

def test_cannot_add_copy_to_missing_book(staff):
    response = staff.post("/books/999/copies", json={"serial_number": "X1"})
    assert response.status_code == 404


# ---------- Borrowing ----------

def test_borrowing_lowers_available_copies(student):
    before = student.get("/books/2").json["available_copies"]
    response = student.post("/copies/4/borrow")
    after = student.get("/books/2").json["available_copies"]
    assert response.status_code == 200
    assert after == before - 1

def test_cannot_borrow_same_copy_twice(student):
    student.post("/copies/4/borrow")
    response = student.post("/copies/4/borrow")
    assert response.status_code == 400

def test_cannot_borrow_damaged_copy(student):
    response = student.post("/copies/3/borrow")
    assert response.status_code == 400

def test_cannot_borrow_as_someone_else(student, staff):
    student.post("/copies/4/borrow", json={"borrower_name": "aiden"})
    loans = staff.get("/borrowings").json["borrowings"]
    loan = [loan for loan in loans if loan["serial_number"] == "201"][0]
    assert loan["borrower_name"] == "harshil"


# ---------- Returning ----------

def test_returned_copy_is_available_again(staff):
    response = staff.post("/copies/2/return")
    assert response.status_code == 200
    assert response.json["status"] == "available"

def test_damaged_return_is_not_available(staff):
    before = staff.get("/books/1").json["available_copies"]
    response = staff.post("/copies/2/return", json={"damaged": True})
    after = staff.get("/books/1").json["available_copies"]
    assert response.json["status"] == "damaged"
    assert after == before

def test_cannot_return_copy_that_is_not_out(staff):
    response = staff.post("/copies/1/return")
    assert response.status_code == 400

def test_overdue_shows_only_late_books(staff):
    loans = staff.get("/borrowings/overdue").json["borrowings"]
    names = [loan["borrower_name"] for loan in loans]
    assert names == ["aiden", "meera"]


# ---------- Logins and permissions ----------

def test_wrong_password_is_refused(client):
    response = client.post("/login", json={"username": "harshil", "password": "wrong"})
    assert response.status_code == 401

def test_cannot_register_as_staff(client):
    client.post("/register", json={
        "username": "sneaky", "password": "abc12345", "role": "staff"
    })
    response = client.post("/login", json={"username": "sneaky", "password": "abc12345"})
    assert response.json["role"] == "student"

def test_must_log_in_to_borrow(client):
    response = client.post("/copies/4/borrow")
    assert response.status_code == 401

def test_student_cannot_add_book(student):
    response = student.post("/books", json={"title": "Hacked", "author": "Harshil"})
    assert response.status_code == 403

def test_student_sees_only_own_loans(student):
    assert student.get("/borrowers/harshil/current").status_code == 200
    assert student.get("/borrowers/aiden/current").status_code == 403

def test_logout_forgets_user(student):
    student.post("/logout")
    assert student.get("/me").status_code == 401

def test_staff_can_delete_book_without_copies(staff):
    response = staff.delete("/books/10")
    assert response.status_code == 200

def test_cannot_delete_book_with_copies(staff):
    response = staff.delete("/books/1")
    assert response.status_code == 409