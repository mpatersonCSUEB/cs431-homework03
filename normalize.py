import os
import sys
import mysql.connector
from mysql.connector import Error

# Load a .env file if present (requires python-dotenv).
# Falls back silently if the package is not installed.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Database connection config ───────────────────────────────────────────────
# Credentials are resolved in this order (highest priority first):
#   1. Environment variables set in the shell
#   2. A .env file in the same directory (copy .env.example → .env)
#   3. The defaults below
#
# Examples:
#   Linux / macOS:
#     DB_PASS=secret python3 normalize.py ...
#
#   Windows (Command Prompt):
#     set DB_PASS=secret && python normalize.py ...
#
#   Windows (PowerShell):
#     $env:DB_PASS="secret"; python normalize.py ...
#
DB_CONFIG = {
    "host":     os.environ.get("DB_HOST", "localhost"),
    "user":     os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASS", ""),
    "database": os.environ.get("DB_NAME", "hw3"),
}


# ── Input parsing ────────────────────────────────────────────────────────────

def parse_input(arg_string):
    """
    Parse the semicolon-delimited argument string.
    Returns a dict with keys 'table', 'pk' (list), 'columns' (list),
    or None if anything is invalid.
    """
    params = {}
    try:
        for part in arg_string.split(";"):
            part = part.strip()
            if not part:
                continue
            key, _, value = part.partition("=")
            key = key.strip()
            value = value.strip()
            if not key or not value:
                return None
            params[key] = value
    except Exception:
        return None

    table = params.get("table", "").strip()
    pk_raw = params.get("pk", "").strip()
    cols_raw = params.get("columns", "").strip()

    if not table or not pk_raw or not cols_raw:
        return None

    pk = [c.strip() for c in pk_raw.split(",") if c.strip()]
    columns = [c.strip() for c in cols_raw.split(",") if c.strip()]

    if not (1 <= len(pk) <= 2):
        return None
    if not (1 <= len(columns) <= 2):
        return None

    return {"table": table, "pk": pk, "columns": columns}


# ── Database connection ───────────────────────────────────────────────────────

def connect_db(config):
    """Connect to MySQL. Print success/failure. Exit on failure."""
    try:
        conn = mysql.connector.connect(**config)
        if conn.is_connected():
            print("Connected to MySQL successfully.")
            return conn
    except Error as e:
        print(f"Connection failed: {e}")
        sys.exit(1)


# ── SQL execution helper ──────────────────────────────────────────────────────

def execute_sql(cursor, sql, sql_log):
    """Execute sql, append it to sql_log, return fetchall rows."""
    sql_log.append(sql)
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        print(f"SQL error: {e}\nQuery: {sql}")
        sys.exit(1)


# ── 1NF check ────────────────────────────────────────────────────────────────

def check_1nf(cursor, table, pk, sql_log):
    """
    1NF: the given PK must be unique across all rows.
    Returns True if 1NF holds, False otherwise.
    """
    pk_cols = ", ".join(pk)

    sql_total = (
        f"-- 1NF: Total row count in {table}\n"
        f"SELECT COUNT(*) AS total_rows\n"
        f"FROM {table};"
    )
    sql_distinct = (
        f"-- 1NF: Distinct primary key ({pk_cols}) count in {table}\n"
        f"SELECT COUNT(*) AS distinct_pk_rows\n"
        f"FROM (\n"
        f"    SELECT DISTINCT {pk_cols}\n"
        f"    FROM {table}\n"
        f") sub;"
    )

    total = execute_sql(cursor, sql_total, sql_log)[0][0]
    distinct = execute_sql(cursor, sql_distinct, sql_log)[0][0]

    return total == distinct


# ── 2NF check ────────────────────────────────────────────────────────────────

def check_2nf(cursor, table, pk, columns, sql_log, is_1nf):
    """
    2NF: no non-key column may depend on a proper subset of the PK.
    Only relevant when the PK is composite (2 columns).
    Returns True if 2NF holds, False otherwise.
    """
    if not is_1nf:
        sql_log.append(
            f"-- 2NF: Skipped for {table} — 1NF does not hold."
        )
        return False

    if len(pk) == 1:
        sql_log.append(
            f"-- 2NF: PK of {table} is simple; 2NF holds automatically."
        )
        return True

    # Composite PK: check all (pk_part, col) pairs for partial dependencies.
    has_partial_dep = False

    for col in columns:
        for pk_part in pk:
            sql = (
                f"-- 2NF: Check partial dependency: {pk_part} -> {col} in {table}\n"
                f"SELECT COUNT(*) AS violations\n"
                f"FROM (\n"
                f"    SELECT COUNT(DISTINCT {col}) AS cnt\n"
                f"    FROM {table}\n"
                f"    GROUP BY {pk_part}\n"
                f"    HAVING cnt > 1\n"
                f") sub;"
            )
            rows = execute_sql(cursor, sql, sql_log)
            violations = rows[0][0]
            # violations == 0 means every value of pk_part maps to exactly
            # one value of col → partial dependency pk_part → col exists.
            if violations == 0:
                has_partial_dep = True

    return not has_partial_dep


# ── 3NF check ────────────────────────────────────────────────────────────────

def check_3nf(cursor, table, columns, sql_log, is_2nf):
    """
    3NF: no non-key column may transitively depend on the PK via another
    non-key column.  With up to 2 non-key columns this reduces to: neither
    col1→col2 nor col2→col1 may hold (unless the determinant is a candidate key).
    Returns True if 3NF holds, False otherwise.
    """
    if not is_2nf:
        sql_log.append(
            f"-- 3NF: Skipped for {table} — 2NF does not hold."
        )
        return False

    if len(columns) < 2:
        sql_log.append(
            f"-- 3NF: Only one non-key column in {table}; "
            f"3NF holds automatically."
        )
        return True

    has_transitive_dep = False

    # Check both directions for each ordered pair.
    for col_a in columns:
        for col_b in columns:
            if col_a == col_b:
                continue

            # ── Superkey guard ────────────────────────────────────────────
            # If col_a is unique across all rows it is a candidate key
            # (superkey).  By 3NF definition, X → Y is allowed when X is
            # a superkey, so this pair cannot be a transitive dependency.
            sql_superkey = (
                f"-- 3NF: Check if {col_a} is a candidate key in {table}\n"
                f"SELECT COUNT(*) AS col_a_not_superkey\n"
                f"FROM (\n"
                f"    SELECT COUNT(DISTINCT {col_a}) AS d,\n"
                f"           COUNT(*) AS t\n"
                f"    FROM {table}\n"
                f") x\n"
                f"WHERE x.d < x.t;"
            )
            rows_sk = execute_sql(cursor, sql_superkey, sql_log)
            col_a_not_superkey = rows_sk[0][0]
            if col_a_not_superkey == 0:
                # col_a is a candidate key — FD is permitted; skip pair.
                continue

            # ── FD check ─────────────────────────────────────────────────
            sql_fd = (
                f"-- 3NF: Check transitive dependency: {col_a} -> {col_b} "
                f"in {table}\n"
                f"SELECT COUNT(*) AS violations\n"
                f"FROM (\n"
                f"    SELECT COUNT(DISTINCT {col_b}) AS cnt\n"
                f"    FROM {table}\n"
                f"    GROUP BY {col_a}\n"
                f"    HAVING cnt > 1\n"
                f") sub;"
            )
            rows_fd = execute_sql(cursor, sql_fd, sql_log)
            violations = rows_fd[0][0]
            # violations == 0 means col_a → col_b holds → transitive dep.
            if violations == 0:
                has_transitive_dep = True

    return not has_transitive_dep


# ── File output ───────────────────────────────────────────────────────────────

def write_results(table, is_1nf, is_2nf, is_3nf):
    """Append normalization results to nf.txt."""
    with open("nf.txt", "a") as f:
        f.write(f"{table}\n")
        f.write(f"1NF {'Y' if is_1nf else 'N'}\n")
        f.write(f"2NF {'Y' if is_2nf else 'N'}\n")
        f.write(f"3NF {'Y' if is_3nf else 'N'}\n")


def write_sql_log(table, pk, columns, sql_log):
    """Append all generated SQL statements to nf.sql."""
    pk_str = ", ".join(pk)
    cols_str = ", ".join(columns)
    header = (
        f"-- ============================================================\n"
        f"-- Table: {table} | PK: {pk_str} | Columns: {cols_str}\n"
        f"-- ============================================================\n"
    )
    with open("nf.sql", "a") as f:
        f.write(header + "\n")
        for statement in sql_log:
            f.write(statement.strip() + "\n\n")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) != 2:
        print("invalid input")
        sys.exit(1)

    parsed = parse_input(sys.argv[1])
    if parsed is None:
        print("invalid input")
        sys.exit(1)

    table = parsed["table"]
    pk = parsed["pk"]
    columns = parsed["columns"]

    conn = connect_db(DB_CONFIG)
    cursor = conn.cursor()

    sql_log = []

    is_1nf = check_1nf(cursor, table, pk, sql_log)
    is_2nf = check_2nf(cursor, table, pk, columns, sql_log, is_1nf)
    is_3nf = check_3nf(cursor, table, columns, sql_log, is_2nf)

    write_results(table, is_1nf, is_2nf, is_3nf)
    write_sql_log(table, pk, columns, sql_log)

    cursor.close()
    conn.close()

    print("Results written to nf.txt and nf.sql")


if __name__ == "__main__":
    main()
