-- Sample data for testing. Titles, authors and ISBNs are made up.

INSERT INTO books (title, author, isbn) VALUES
    ('Engineering Physics', 'A. Kumar', '9780000000001'),
    ('Discrete Maths', 'R. Rao', '9780000000002'),
    ('Data Structures in C', 'S. Iyer', '9780000000003'),
    ('Operating Systems Basics', 'M. Thomas', '9780000000004'),
    ('Introduction to Python', 'N. Verma', '9780000000005'),
    ('Engineering Chemistry', 'P. Nair', '9780000000006'),
    ('Calculus for Engineers', 'R. Rao', '9780000000007'),
    ('Calculus for Engineers', 'R. Rao', '9780000000008'),
    ('Technical English', 'L. Joseph', '9780000000009'),
    ('Old Lab Manual', 'VIT Staff', NULL);

INSERT INTO copies (serial_number, book_id, status) VALUES
    ('101', 1, 'available'),
    ('102', 1, 'borrowed'),
    ('103', 1, 'damaged'),
    ('201', 2, 'available'),
    ('202', 2, 'available'),
    ('301', 3, 'borrowed'),
    ('302', 3, 'borrowed'),
    ('401', 4, 'available'),
    ('402', 4, 'borrowed'),
    ('501', 5, 'available'),
    ('502', 5, 'available'),
    ('503', 5, 'available'),
    ('601', 6, 'damaged'),
    ('701', 7, 'available'),
    ('801', 8, 'available'),
    ('901', 9, 'available');

-- Books still out. Dates are worked out from today, so some are always overdue.
INSERT INTO borrowings (copy_id, borrower_name, borrow_date, due_date) VALUES
    (2, 'Aiden', date('now', '-20 days'), date('now', '-6 days')),
    (6, 'Harshil', date('now', '-3 days'), date('now', '+11 days')),
    (7, 'Meera', date('now', '-16 days'), date('now', '-2 days')),
    (9, 'Harshil', date('now', '-10 days'), date('now', '+4 days'));

-- Books already returned.
INSERT INTO borrowings (copy_id, borrower_name, borrow_date, due_date, return_date) VALUES
    (1, 'Harshil', date('now', '-60 days'), date('now', '-46 days'), date('now', '-50 days')),
    (1, 'Meera', date('now', '-40 days'), date('now', '-26 days'), date('now', '-30 days')),
    (13, 'Aiden', date('now', '-35 days'), date('now', '-21 days'), date('now', '-22 days'));