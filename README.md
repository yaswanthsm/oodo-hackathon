# Nexora AI HRMS - Human Resource Management System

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

The `.venv`, `node_modules`, `.env`, and `*.db` files are not committed to Git. On a fresh clone, install the dependencies again. The backend creates and seeds `backend\nexora.db` automatically when it starts.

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
Example: NXRJODO20260002

## API Docs
http://localhost:8010/docs

### Demo Accounts
Use these accounts to view the application locally. Demo workers use the same password.

| Role | Name | Email | Login ID | Password |
| --- | --- | --- | --- | --- |
| Admin | Demo Admin | `demo@nexora.ai` | `NXRDEAD20260001` | `Demo@12345` |
| Employee | Aarav Mehta | `worker01@nexora.ai` | `NXRAAME20260002` | `Worker@12345` |
| Employee | Isha Nair | `worker02@nexora.ai` | `NXRISNA20260003` | `Worker@12345` |
| Employee | Rohan Kapoor | `worker03@nexora.ai` | `NXRROKA20260004` | `Worker@12345` |
| Employee | Meera Sharma | `worker04@nexora.ai` | `NXRMESH20260005` | `Worker@12345` |
| Employee | Kabir Singh | `worker05@nexora.ai` | `NXRKASI20260006` | `Worker@12345` |
| Employee | Ananya Rao | `worker06@nexora.ai` | `NXRANRA20260007` | `Worker@12345` |
| Employee | Vikram Joshi | `worker07@nexora.ai` | `NXRVIJO20260008` | `Worker@12345` |
| Employee | Priya Menon | `worker08@nexora.ai` | `NXRPRME20260009` | `Worker@12345` |
| Employee | Arjun Patel | `worker09@nexora.ai` | `NXRARPA20260010` | `Worker@12345` |
| Employee | Nisha Verma | `worker10@nexora.ai` | `NXRNIVE20260011` | `Worker@12345` |
| Employee | Dev Malhotra | `worker11@nexora.ai` | `NXRDEMA20260012` | `Worker@12345` |
| Employee | Tara Iyer | `worker12@nexora.ai` | `NXRTAIY20260013` | `Worker@12345` |

Demo data includes varied attendance records and leave requests for every active Nexora AI demo user. Leave days are calculated from the selected start and end dates; they are not fixed by the leave type.
