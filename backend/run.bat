@echo off
echo Starting Nexora AI HRMS Backend...
cd /d "%~dp0"

if not exist .venv\Scripts\python.exe (
    echo Creating Python virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate

echo Installing backend dependencies...
python -m pip install -r requirements.txt

python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
