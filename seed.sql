INSERT INTO books (title, author, isbn) VALUES ('Engineering Physics', 'A. Kumar', '9780000000001');
INSERT INTO books (title, author, isbn) VALUES ('Discrete Maths', 'R. Rao', '9780000000002');

INSERT INTO copies (serial_number, book_id, status) VALUES
    ('101', 1, 'available'),
    ('102', 1, 'borrowed'),
    ('103', 1, 'damaged'),
    ('201', 2, 'available'),
    ('202', 2, 'available');

INSERT INTO borrowings (copy_id, borrower_name, borrow_date, due_date) VALUES
    (2, 'Aiden', '2026-12-20', '2027-01-03');