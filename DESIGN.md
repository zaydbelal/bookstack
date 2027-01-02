# BookStack Design

## 1. Problem and users
Problem: Tracking by hand is a slow and unreliable task. It is prone to making mistakes such as miscounting, which will hinder user experience. During CATs or FATs, students will have no way of knowing if the book they want is even available in the library.

Users: There are 2 main groups of users, which are the staff and the students. Students want assurance and ease in getting physical copies, while staff want an accurate and reliable way to track borrowers and the number of books in the library.

## 2. Requirements

### Students
- A student can search for a book by title and author name
- A student can view the number of copies which are available for borrowing
- A student can borrow an available copy online
- A student can see the books which they have borrowed as well as due dates
- A student can see their borrowing history
### Library Staff
- Staff can add or remove books from the catalogue
- Staff can review that a book has been returned
- Staff can view all borrowings that are ongoing
- Staff can edit a book's details and add copies
- Staff can view overdue books
## 3. Assumptions
- A loan lasts 14 days.
- Everyone who registers is a student. Staff accounts are set up separately.
- Editing a book replaces all its details, so the ISBN must be sent again or it will be cleared.
- Staff check each book's condition when it is returned.
- Staff include the edition in the title when a book has more than one.
## 4. Architecture

1. Bookstack is a Flask app, the data is stored in SQLite
2. When someone sends a request, Flask finds a matching route and runs its function
3. For protected routes, it checks who is logged in and whether their role allows the action
4. It opens the database with get_db() and reads or changes the data and then closes it
5. It sends back JSON with a status code 200 if it worked or 404 if something isnt found

## 5. Database design
- **users**: username, password hash and role (student or staff). One row per person.
- **books**: title, author and ISBN. One row per title and edition.
- **copies**: serial number, which book it belongs to, and status (available, borrowed, damaged). One row per physical copy.
- **borrowings**: which copy, who borrowed it, borrow date, due date and return date. One row per loan.

A loan points to a copy and a user, and a copy points to a book.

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
| DELETE | /books/1 | Staff | Remove a book that has no copies |

## 7. Key decisions
### Decision: Use ISBN to identify a book
- **Problem**: The same book could be added twice, so a student would see the same book as 2 different results
- **Options**: Same title, same title and author, or same ISBN
-  **Choice and reason**: ISBN, because it is a unique number per book even if the title and author are the same for different editions
-  **Trade off**: Old books without ISBNs are prone to being added twice
### Decision: Only staff can record book returns
-**Problem**: A student could return a book damaged without reporting it. They could also mark a book as returned while still keeping it
**Options**: Studetn can record their own returns or staff can do them
**Choice and reason**: Staff, because they can physically check the book for any damages
**Trade off**: Less convenient since students can only return books when the desk is open
### Decision: Store passwords as salted hashes
- **Problem**: If the database was stolen, plain passwords would let someone into every account, including staff, and into other sites where people reuse the same password
- **Options**: Plain text, a fast hash such as SHA-256, or a slow salted hash (scrypt)
- **Choice and reason**: Using scrypt. It is slow, so guessing passwords takes much longer and the salt means two users with the same password have different hashes
- **Trade-off**: Nobody can look up a forgotten password, so BookStack would need a way to reset it
### Decision: Count available copies instead of storing the number
- **Problem**: A stored number can go out of date. If a copy is damaged and the number isn't updated a student could see copies are available even if thats not the case
- **Options**: Store a number for each book and update it or count the available copies each time
- **Choice and reason**: Count the copies, because the count always takes into consideration the real status of each copy
- **Trade-off**: Counting on every search takes longer, which could become slow with a very large catalogue
### Decision: Borrowing online holds the copy straight away
- **Problem**: A student could travel to the library and find that the last copy has just gone
- **Options**: A separate reservation step or marking the copy as borrowed as soon as the student borrows it online
- **Choice and reason**: Mark it straight away because it solves the problem without a second system
- **Trade-off**: A copy that is never collected stays unavailable until staff record a return

## 8. Limitations and future work
- A student can borrow any number of books
- A book can only be removed if it has no copies to protect the loan history.
- Copies that are borrowed online but never collected aren't released automatically.
- A forgotten password can't be reset. A code sent to the VIT email would solve this.
- The edition is part of the title. A separate column would let students filter by edition.
- Scanning a student ID card could fill in the sign-up form.
- Smart search using AI could find books from a description, such as "wave dynamics for my physics CAT".