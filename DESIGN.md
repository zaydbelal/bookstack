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
Editing a book replaces all its details, so the ISBN must be sent again or it will be cleared.
## 4. Architecture

## 5. Database design
- **books**: stores title and author One row per title
- **copies**: stores serial number, which book it belongs to, and status (available, borrowed, damaged). One row per physical copy
- **borrowings**: borrower name, copy serial number, borrow date, due date, and return date. One row per time a book is borrowed.

## 6. API structure

## 7. Key decisions
### Decision: Use ISBN to identify a book
- **Problem**: The same book could be added twice, so a student would see the same book as 2 different results
- **Options**: Same title, same title and author, or same ISBN
-  **Choice and reason**: ISBN, because it is a unique number per book even if the title and author are the same for different editions
-  **Trade off**: Old books without ISBNs are prone to being added twice
## 8. Limitations and future work