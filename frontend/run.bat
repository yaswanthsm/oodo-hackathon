@echo off
echo Starting Nexora AI HRMS Frontend...
cd /d "%~dp0"

if not exist node_modules (
    echo Installing frontend dependencies...
    npm.cmd install
)

npm.cmd run dev
