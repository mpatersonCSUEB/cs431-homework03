#!/usr/bin/env bash
# ============================================================
# run_tests.sh — Reload test DB and run all normalization checks
# ============================================================

set -euo pipefail

# ── Detect MySQL credentials ─────────────────────────────────
# Override by setting env vars before running:
#   DB_USER=myuser DB_PASS=mypass bash run_tests.sh
DB_USER="${DB_USER:-root}"
DB_PASS="${DB_PASS:-}"
DB_NAME="${DB_NAME:-hw3}"

# Build the MySQL auth flags once.
MYSQL_AUTH="-u ${DB_USER}"
if [ -n "${DB_PASS}" ]; then
    MYSQL_AUTH="${MYSQL_AUTH} -p${DB_PASS}"
fi

echo
echo "============================================================"
echo " Reloading test database..."
echo "============================================================"
mysql ${MYSQL_AUTH} "${DB_NAME}" < setup_test_db.sql
echo "Done."

# Clear output files so each full run produces a clean result.
> nf.txt
> nf.sql

echo
echo "============================================================"
echo " Running tests..."
echo "============================================================"

echo
echo "[1/4] test_not1nf  (expect: 1NF N, 2NF N, 3NF N)"
python3 normalize.py "table=test_not1nf;pk=id;columns=a,b"

echo
echo "[2/4] test_not2nf  (expect: 1NF Y, 2NF N, 3NF N)"
python3 normalize.py "table=test_not2nf;pk=student_id,course_id;columns=grade,student_name"

echo
echo "[3/4] test_not3nf  (expect: 1NF Y, 2NF Y, 3NF N)"
python3 normalize.py "table=test_not3nf;pk=student_id;columns=zip_code,city"

echo
echo "[4/4] test_3nf     (expect: 1NF Y, 2NF Y, 3NF Y)"
python3 normalize.py "table=test_3nf;pk=employee_id;columns=name,department"

echo
echo "============================================================"
echo " Results (nf.txt):"
echo "============================================================"
cat nf.txt

echo
echo "============================================================"
echo " Done. Full SQL log saved to nf.sql."
echo "============================================================"
