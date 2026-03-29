# CS431 Homework 3 — SQL Normalization Checker
**Instructor:** Xiantian Zhou
**Student:** Michael Paterson (cr3665)

---

Given a MySQL table, a proposed primary key, and a list of non-key columns, this program checks whether the table satisfies **1NF**, **2NF**, and **3NF** — entirely through generated SQL queries.

Results are written to `nf.txt`; all generated SQL is logged to `nf.sql`.

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.8+ |
| MySQL | 5.7+ / 8.0+ |

---

## Installation

```bash
# 1. Clone the repo
git clone <repo-url>
cd hw3

# 2. Install Python dependencies
pip install -r requirements.txt
```

---

## Configuration

Credentials are loaded from a `.env` file (easiest) or shell environment variables.
**The `.env` file is listed in `.gitignore` and will never be committed.**

```bash
# Copy the template
cp .env.example .env

# Edit .env with your MySQL credentials
DB_HOST=localhost
DB_USER=root
DB_PASS=your_password
DB_NAME=hw3
```

Alternatively, pass credentials inline without a `.env` file:

```bash
# Linux / macOS
DB_PASS=secret python3 normalize.py "..."

# Windows (Command Prompt)
set DB_PASS=secret && python normalize.py "..."

# Windows (PowerShell)
$env:DB_PASS="secret"; python normalize.py "..."
```

---

## Usage

```bash
python3 normalize.py "table=<table>;pk=<col1[,col2]>;columns=<col1[,col2]>"
```

| Parameter | Description | Limit |
|---|---|---|
| `table` | Table name in the database | — |
| `pk` | Primary key attribute(s), comma-separated | 1–2 columns |
| `columns` | Non-key columns, comma-separated | 1–2 columns |

### Examples

```bash
# Simple primary key
python3 normalize.py "table=student;pk=student_id;columns=zip_code,city"

# Composite primary key
python3 normalize.py "table=enrollment;pk=student_id,course_id;columns=grade,student_name"
```

### Output — `nf.txt`

```
enrollment
1NF Y
2NF N
3NF N
```

---

## Running the Tests

### 1. Build the test database (run once)

```bash
# Linux / macOS / Windows (cmd)
mysql -u root -p < setup_test_db.sql

# Windows (PowerShell)
Get-Content setup_test_db.sql | mysql -u root -p
```

This creates the `hw3` database with four test tables.

### 2. Run all normalization tests

```bash
# Linux / macOS
chmod +x run_tests.sh
./run_tests.sh

# Windows
run_tests.bat
```

Expected results:

| Table | 1NF | 2NF | 3NF | Reason |
|---|---|---|---|---|
| `test_not1nf` | N | N | N | Duplicate primary key values |
| `test_not2nf` | Y | N | N | Partial dependency on composite PK |
| `test_not3nf` | Y | Y | N | Transitive dependency between non-key columns |
| `test_3nf` | Y | Y | Y | Fully normalized |

### 3. Run invalid input tests

```bash
# Linux / macOS
chmod +x run_invalid_tests.sh
./run_invalid_tests.sh

# Windows
run_invalid_tests.bat
```

---

## Project Structure

```
hw3/
├── normalize.py           # Main program
├── setup_test_db.sql      # Creates and populates the hw3 test database
├── run_tests.bat          # Runs all normalization tests (Windows)
├── run_tests.sh           # Runs all normalization tests (Linux/macOS)
├── run_invalid_tests.bat  # Runs invalid input tests (Windows)
├── run_invalid_tests.sh   # Runs invalid input tests (Linux/macOS)
├── requirements.txt       # Python dependencies
├── .env.example           # Credentials template — copy to .env
├── .gitignore
└── README.md
```

---

## How It Works

All normalization logic runs as SQL queries against the live database.
Python only evaluates the scalar counts returned — no row-by-row processing occurs outside the database.

| Check | SQL Strategy |
|---|---|
| **1NF** | Compare `COUNT(*)` vs `COUNT(DISTINCT pk)` — equal means the PK is unique |
| **2NF** | For each `(pk_part, non-key col)` pair: `GROUP BY pk_part HAVING COUNT(DISTINCT col) > 1` — zero violations means a partial dependency exists |
| **3NF** | For each `(col_a, col_b)` pair: first verify `col_a` is not a candidate key, then check `GROUP BY col_a HAVING COUNT(DISTINCT col_b) > 1` — zero violations means a transitive dependency exists |
