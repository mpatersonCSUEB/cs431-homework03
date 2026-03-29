#!/usr/bin/env bash
# ============================================================
# run_invalid_tests.sh — Verify graceful handling of bad input
# ============================================================

# Do NOT use set -e here — invalid-input tests are expected to
# return non-zero exit codes and we want all cases to run.

echo
echo "============================================================"
echo " Invalid Input Tests"
echo "============================================================"

echo
echo "[1] No arguments at all"
echo "    Expect: invalid input"
python3 normalize.py
echo

echo "[2] Empty string"
echo "    Expect: invalid input"
python3 normalize.py ""
echo

echo "[3] Missing table parameter"
echo "    Expect: invalid input"
python3 normalize.py "pk=id;columns=a,b"
echo

echo "[4] Missing pk parameter"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;columns=a,b"
echo

echo "[5] Missing columns parameter"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;pk=id"
echo

echo "[6] PK with 3 columns (exceeds max of 2)"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;pk=a,b,c;columns=x,y"
echo

echo "[7] Columns with 3 values (exceeds max of 2)"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;pk=id;columns=a,b,c"
echo

echo "[8] Empty pk value"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;pk=;columns=a,b"
echo

echo "[9] Empty columns value"
echo "    Expect: invalid input"
python3 normalize.py "table=test_3nf;pk=id;columns="
echo

echo "[10] Malformed input (no = signs)"
echo "     Expect: invalid input"
python3 normalize.py "this is not valid"
echo

echo "[11] Extra argument (two separate CLI args)"
echo "     Expect: invalid input"
python3 normalize.py "table=test_3nf" "pk=id;columns=a,b"
echo

echo "[12] Table does not exist in the database"
echo "     Expect: connection success, then SQL error (no crash)"
python3 normalize.py "table=nonexistent_table;pk=id;columns=a,b"
echo

echo "============================================================"
echo " Invalid input tests complete."
echo "============================================================"
