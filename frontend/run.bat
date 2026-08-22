@echo off
echo Starting Dayflow HRMS Frontend...
cd /d "%~dp0"

if not exist node_modules (
    echo Installing frontend dependencies...
    npm.cmd install
)

npm.cmd run dev
