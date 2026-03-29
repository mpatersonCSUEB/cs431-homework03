@echo off
:: ============================================================
:: run_tests.bat — Reload test DB and run all normalization checks
:: ============================================================

echo.
echo ============================================================
echo  Reloading test database...
echo ============================================================
mysql -u root -pPassword12# hw3 < setup_test_db.sql
if %ERRORLEVEL% neq 0 (
    echo ERROR: Failed to reload test database. Aborting.
    exit /b 1
)
echo Done.

:: Clear output files so each full run produces a clean result.
echo. > nf.txt
echo. > nf.sql

echo.
echo ============================================================
echo  Running tests...
echo ============================================================

echo.
echo [1/4] test_not1nf  (expect: 1NF N, 2NF N, 3NF N)
python normalize.py "table=test_not1nf;pk=id;columns=a,b"

echo.
echo [2/4] test_not2nf  (expect: 1NF Y, 2NF N, 3NF N)
python normalize.py "table=test_not2nf;pk=student_id,course_id;columns=grade,student_name"

echo.
echo [3/4] test_not3nf  (expect: 1NF Y, 2NF Y, 3NF N)
python normalize.py "table=test_not3nf;pk=student_id;columns=zip_code,city"

echo.
echo [4/4] test_3nf     (expect: 1NF Y, 2NF Y, 3NF Y)
python normalize.py "table=test_3nf;pk=employee_id;columns=name,department"

echo.
echo ============================================================
echo  Results (nf.txt):
echo ============================================================
type nf.txt

echo.
echo ============================================================
echo  Done. Full SQL log saved to nf.sql.
echo ============================================================
