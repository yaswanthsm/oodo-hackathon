# Dayflow HRMS - Human Resource Management System

## Quick Start

### Backend
```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8010
```

### Frontend
```
cd frontend
npm install
npm run dev
```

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

### Demo Account
Use this account to view the application locally:

- Email: `demo@dayflow.com`
- Password: `Demo@12345`
- Login ID: `DFLDEAD20260001`
- Role: Admin

Worker preview:

- Email: `worker01@dayflow.com`
- Password: `Worker@12345`
- Login ID: `DFLAAME20260002`
- Role: Employee
