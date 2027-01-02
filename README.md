# BookStack

BookStack is the backend for a library system at VIT. Students can search for books, see how many copies are available and borrow them online, while staff manage the catalogue, returns and overdue books.

## Features
- Search books by title or author, with available copies shown
- Borrow online, and see your current loans and history
- Staff can add, edit and remove books, and add copies
- Staff record returns, including damaged copies, and see overdue books
- Separate student and staff accounts, with hashed passwords

## Tech stack
- **Python and Flask**: I was more comfortable with Python, and Flask is small enough for me to understand every part of the project.
- **SQLite**: it is built into Python and keeps everything in one file, so anyone can run the project without installing a database server.
- **pytest**: for automated tests.

## Setup
You need Python 3 and the `sqlite3` command.

```bash
git clone https://github.com/zaydbelal/bookstack.git
cd bookstack
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
sqlite3 bookstack.db < schema.sql
sqlite3 bookstack.db < seed.sql
flask run --port 5001
```

Then open http://127.0.0.1:5001/books

## Environment variables
| Name | What it does | Default |
|---|---|---|
| SECRET_KEY | Signs login sessions. Set your own if you put this online. | dev-key |

## Sample accounts
| Username | Password | Role |
|---|---|---|
| librarian | books456 | Staff |
| harshil | cricket123 | Student |
| aiden | cricket123 | Student |
| meera | cricket123 | Student |

## Example
Log in as a student and borrow a book:

```bash
curl -c cookies.txt -X POST http://127.0.0.1:5001/login -H "Content-Type: application/json" -d '{"username": "harshil", "password": "cricket123"}'
curl -b cookies.txt -X POST http://127.0.0.1:5001/copies/4/borrow
```

## Tests
```bash
pytest
```

## More
- [DESIGN.md](DESIGN.md): architecture, database, API and key decisions
- [AI_USE.md](AI_USE.md): how AI was used
