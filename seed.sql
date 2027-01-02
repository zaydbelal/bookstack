-- Sample data for testing. Titles, authors and ISBNs are made up.
INSERT INTO users (username, password_hash, role) VALUES
    ('librarian', 'scrypt:32768:8:1$SyY4rnFiGtA9dhnf$36bbef32038d8501a5ec0543bd56890c13ae2c00e1a9e9b8c70b45d0926d0c44c583b2b83c5b67dd9fa67a3b395e6f3233f3a3babfcbce83961b1be56b56c502', 'staff'),
    ('harshil', 'scrypt:32768:8:1$lc8yPb36qf7ZH7ye$dd9e4c16b4b9881da618a514c681aa1c5fbcd1b58edef11cccb29fed91611cf021734b0c91d79e04c53645c3d603321fc8db81599d3bb8b8ceec46d7f78d641f', 'student'),
    ('aiden', 'scrypt:32768:8:1$56Uxz28J6L936aDc$a16e5dd8bb60c0c37901856d80ec3392f5281dd308bd70f02523b3c13fc94996c0d361c3408dbf901b2b1a2c11d6990bc062a88c70d0954291161f85fa495985', 'student'),
    ('meera', 'scrypt:32768:8:1$MmD0hNKbYKNPK6Ww$43827931fa9be1ca5cc6bf2ebc34c6c9b9d7e4803967fde43445fdbf7d6da26c36d28c7580be253a1fa21ec7ed925f143272e0a5f2eafe29d85d861017916990', 'student');

INSERT INTO books (title, author, isbn) VALUES
    ('Engineering Physics', 'A. Kumar', '9780000000001'),
    ('Discrete Maths', 'R. Rao', '9780000000002'),
    ('Data Structures in C', 'S. Iyer', '9780000000003'),
    ('Operating Systems Basics', 'M. Thomas', '9780000000004'),
    ('Introduction to Python', 'N. Verma', '9780000000005'),
    ('Engineering Chemistry', 'P. Nair', '9780000000006'),
    ('Calculus for Engineers', 'R. Rao', '9780000000007'),
    ('Calculus for Engineers 2nd Edition', 'R. Rao', '9780000000008'),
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
    (2, 'aiden', date('now', '-20 days'), date('now', '-6 days')),
    (6, 'harshil', date('now', '-3 days'), date('now', '+11 days')),
    (7, 'meera', date('now', '-16 days'), date('now', '-2 days')),
    (9, 'harshil', date('now', '-10 days'), date('now', '+4 days'));

-- Books already returned.
INSERT INTO borrowings (copy_id, borrower_name, borrow_date, due_date, return_date) VALUES
    (1, 'harshil', date('now', '-60 days'), date('now', '-46 days'), date('now', '-50 days')),
    (1, 'meera', date('now', '-40 days'), date('now', '-26 days'), date('now', '-30 days')),
    (13, 'aiden', date('now', '-35 days'), date('now', '-21 days'), date('now', '-22 days'));