# Dayflow HRMS - Human Resource Management System

## Quick Start

Run the backend and frontend in two separate terminals.

### Backend API
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8010
```

Backend docs: http://localhost:8010/docs

### Frontend App
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the local Vite URL shown in the terminal, usually http://localhost:5173/. If that port is busy, Vite will print the next available port.

### Windows Shortcut
You can also run these in two separate terminals:
```powershell
backend\run.bat
frontend\run.bat
```

The `.venv`, `node_modules`, `.env`, and `*.db` files are not committed to Git. On a fresh clone, install the dependencies again. The backend creates and seeds `backend\dayflow.db` automatically when it starts.

If PowerShell shows `npm.ps1 cannot be loaded because running scripts is disabled`, use `npm.cmd` instead of `npm`.

If the backend shows `WinError 10048` on port `8010`, another backend is already running. Stop that terminal/process or run uvicorn on a different port and update `frontend\src\api.js`.

## Features
- Company signup with auto-generated Login IDs
- Employee management with role-based access
- Attendance check-in/check-out
- Leave management with approval workflow
- Payroll with auto-calculated salary components

## Login ID Format
[CompanyCode][First2][Last2][Year][Serial]
Example: TNJODO20260002

## API Docs
http://localhost:8010/docs

### Demo Accounts
Use these accounts to view the application locally. Demo workers use the same password.

| Role | Name | Email | Login ID | Password |
| --- | --- | --- | --- | --- |
| Admin | Demo Admin | `demo@dayflow.com` | `DFLDEAD20260001` | `Demo@12345` |
| Employee | Aarav Mehta | `worker01@dayflow.com` | `DFLAAME20260002` | `Worker@12345` |
| Employee | Isha Nair | `worker02@dayflow.com` | `DFLISNA20260003` | `Worker@12345` |
| Employee | Rohan Kapoor | `worker03@dayflow.com` | `DFLROKA20260004` | `Worker@12345` |
| Employee | Meera Sharma | `worker04@dayflow.com` | `DFLMESH20260005` | `Worker@12345` |
| Employee | Kabir Singh | `worker05@dayflow.com` | `DFLKASI20260006` | `Worker@12345` |
| Employee | Ananya Rao | `worker06@dayflow.com` | `DFLANRA20260007` | `Worker@12345` |
| Employee | Vikram Joshi | `worker07@dayflow.com` | `DFLVIJO20260008` | `Worker@12345` |
| Employee | Priya Menon | `worker08@dayflow.com` | `DFLPRME20260009` | `Worker@12345` |
| Employee | Arjun Patel | `worker09@dayflow.com` | `DFLARPA20260010` | `Worker@12345` |
| Employee | Nisha Verma | `worker10@dayflow.com` | `DFLNIVE20260011` | `Worker@12345` |
| Employee | Dev Malhotra | `worker11@dayflow.com` | `DFLDEMA20260012` | `Worker@12345` |
| Employee | Tara Iyer | `worker12@dayflow.com` | `DFLTAIY20260013` | `Worker@12345` |

Demo data includes varied attendance records and leave requests for every active Dayflow demo user. Leave days are entered per request by the user; they are not fixed by the leave type.
