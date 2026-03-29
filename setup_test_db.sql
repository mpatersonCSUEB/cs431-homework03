-- ============================================================
-- HW3 Test Database Setup
-- Run once to create the database and all test tables.
-- Usage: mysql -u root -p < setup_test_db.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS hw3;
USE hw3;

-- ============================================================
-- test_not1nf
-- PK: id  |  Columns: a, b
-- Expected: 1NF N, 2NF N, 3NF N
-- Reason: duplicate id values → PK is invalid
-- ============================================================
DROP TABLE IF EXISTS test_not1nf;
CREATE TABLE test_not1nf (
    id  INT,
    a   VARCHAR(50),
    b   VARCHAR(50)
);
INSERT INTO test_not1nf VALUES
    (1, 'alpha',   'red'),
    (2, 'beta',    'blue'),
    (2, 'gamma',   'green'),   -- duplicate id
    (3, 'delta',   'red');

-- ============================================================
-- test_not2nf
-- PK: student_id, course_id  |  Columns: grade, student_name
-- Expected: 1NF Y, 2NF N, 3NF N
-- Reason: student_name depends only on student_id (partial dep)
-- ============================================================
DROP TABLE IF EXISTS test_not2nf;
CREATE TABLE test_not2nf (
    student_id   INT,
    course_id    INT,
    grade        CHAR(1),
    student_name VARCHAR(50)
);
INSERT INTO test_not2nf VALUES
    (1, 101, 'A', 'Alice'),
    (1, 102, 'B', 'Alice'),   -- student_name repeats for student_id=1
    (2, 101, 'C', 'Bob'),
    (2, 103, 'A', 'Bob');     -- student_name repeats for student_id=2

-- ============================================================
-- test_not3nf
-- PK: student_id  |  Columns: zip_code, city
-- Expected: 1NF Y, 2NF Y, 3NF N
-- Reason: zip_code -> city (transitive dependency)
-- ============================================================
DROP TABLE IF EXISTS test_not3nf;
CREATE TABLE test_not3nf (
    student_id INT,
    zip_code   CHAR(5),
    city       VARCHAR(50)
);
INSERT INTO test_not3nf VALUES
    (1, '94542', 'Hayward'),
    (2, '94542', 'Hayward'),  -- same zip → same city (zip_code → city)
    (3, '94601', 'Oakland'),
    (4, '94601', 'Oakland');  -- same zip → same city

-- ============================================================
-- test_3nf
-- PK: employee_id  |  Columns: name, department
-- Expected: 1NF Y, 2NF Y, 3NF Y
-- Reason: no partial or transitive dependencies
-- ============================================================
DROP TABLE IF EXISTS test_3nf;
CREATE TABLE test_3nf (
    employee_id INT,
    name        VARCHAR(50),
    department  VARCHAR(50)
);
INSERT INTO test_3nf VALUES
    (1, 'Alice',   'Engineering'),
    (2, 'Bob',     'Marketing'),
    (3, 'Charlie', 'Engineering'),
    (4, 'Alice',   'HR');           -- duplicate name, different dept: name ↛ dept
