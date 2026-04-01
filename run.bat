@echo off
echo === Data Engineering Academy ===
echo.

cd /d "%~dp0"

echo Installing dependencies...
pip install -r requirements.txt -q

echo.
echo Seeding database...
python seed_data.py

echo.
echo Starting server at http://localhost:5000
python app.py
