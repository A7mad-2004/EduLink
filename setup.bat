@echo off
cd /d "%~dp0"
echo [1/4] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate
echo [2/4] Installing Django...
pip install django
echo [3/4] Running migrations...
python manage.py migrate
echo [4/4] Starting server at http://127.0.0.1:8000
python manage.py runserver
pause
