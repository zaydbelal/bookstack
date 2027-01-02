# BookStack Design

## 1. Problem and users
Problem: Tracking by hand is a slow and unreliable task. It is prone to making mistakes such as miscounting, which will hinder user experience. During CATs or FATs, students will have no way of knowing if the book they want is even available in the library.

Users: There are 2 main groups of users, which are the staff and the students. Students want assurance and ease in getting physical copies, while staff want an accurate and reliable way to track borrowers and the number of books in the library.

## 2. Requirements

### Students
- A student can search for a book by title and author name
- A student can view the number of copies which are available for borrowing
- A student can reserve a book online before going to the library
- A student can see the books which they have borrowed as well as due dates
- A student can see their borrowing history
### Library Staff
- Staff can add or remove books from the catalogue
- Staff can record that a book has been borrowed or returned
- Staff can view all borrowings that are ongoing
## 3. Assumptions
- Editing a book replaces all its details, so the ISBN must be sent again or it will be cleared.
- Loans last 14 days. Everyone who signs up is a student. Any logged-in user can borrow.
## 4. Architecture

## 5. Database design
- **books**: stores title and author One row per title
- **copies**: stores serial number, which book it belongs to, and status (available, borrowed, damaged). One row per physical copy
- **borrowings**: borrower name, copy serial number, borrow date, due date, and return date. One row per time a book is borrowed.

## 6. API structure
| Method | Address | Who | What it does |
|---|---|---|---|
| POST | /register | Anyone | Create a student account |
| POST | /login | Anyone | Log in |
| POST | /logout | Anyone | Log out |
| GET | /me | Logged in | See your own account |
| GET | /books?q=word | Anyone | Search by title or author |
| GET | /books/1 | Anyone | View one book |
| POST | /books | Staff | Add a book |
| PUT | /books/1 | Staff | Edit a book |
| POST | /books/1/copies | Staff | Add a copy |
| POST | /copies/1/borrow | Logged in | Borrow a copy |
| POST | /copies/1/return | Staff | Record a return, optionally damaged |
| GET | /borrowers/name/current | That person or staff | Books they have now |
| GET | /borrowers/name/history | That person or staff | Books they returned |
| GET | /borrowings | Staff | Every book that is out |
| GET | /borrowings/overdue | Staff | Late books |

## 7. Key decisions
### Decision: Use ISBN to identify a book
- **Problem**: The same book could be added twice, so a student would see the same book as 2 different results
- **Options**: Same title, same title and author, or same ISBN
-  **Choice and reason**: ISBN, because it is a unique number per book even if the title and author are the same for different editions
-  **Trade off**: Old books without ISBNs are prone to being added twice
## 8. Limitations and future work