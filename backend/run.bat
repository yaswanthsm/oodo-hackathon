@echo off
echo Starting Dayflow HRMS Backend...
cd /d "%~dp0"
call .venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
