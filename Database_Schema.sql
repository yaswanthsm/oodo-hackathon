-- Nexora AI HRMS Database Schema

CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10) UNIQUE NOT NULL,
    logo_url TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login_id VARCHAR(20) UNIQUE NOT NULL,
    company_id INTEGER REFERENCES companies(id),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) DEFAULT '',
    role VARCHAR(10) NOT NULL CHECK (role IN ('admin', 'hr', 'employee')),
    profile_picture TEXT DEFAULT '',
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE employee_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE REFERENCES users(id),
    date_of_birth DATE,
    gender VARCHAR(10) DEFAULT '',
    address TEXT DEFAULT '',
    marital_status VARCHAR(20) DEFAULT '',
    date_of_joining DATE NOT NULL,
    department VARCHAR(50) DEFAULT '',
    designation VARCHAR(50) DEFAULT '',
    manager_id INTEGER REFERENCES users(id),
    location VARCHAR(100) DEFAULT '',
    bank_name VARCHAR(100) DEFAULT '',
    account_number VARCHAR(20) DEFAULT '',
    ifsc_code VARCHAR(15) DEFAULT '',
    pan_number VARCHAR(15) DEFAULT ''
);

CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    date DATE NOT NULL,
    check_in TIME,
    check_out TIME,
    status VARCHAR(10) DEFAULT 'absent',
    work_hours REAL DEFAULT 0.0,
    extra_hours REAL DEFAULT 0.0,
    UNIQUE(user_id, date)
);

CREATE TABLE leave_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) NOT NULL,
    days_allowed INTEGER DEFAULT 24
);

CREATE TABLE leave_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    leave_type_id INTEGER REFERENCES leave_types(id),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    days INTEGER NOT NULL,
    remarks TEXT DEFAULT '',
    attachment_url TEXT DEFAULT '',
    status VARCHAR(10) DEFAULT 'pending',
    approved_by INTEGER REFERENCES users(id),
    approval_comment TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE salary_structures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE REFERENCES users(id),
    monthly_wage REAL NOT NULL,
    yearly_wage REAL NOT NULL,
    working_days_per_week INTEGER DEFAULT 6,
    break_time_hours REAL DEFAULT 1.0,
    basic_salary REAL DEFAULT 0.0,
    house_rent_allowance REAL DEFAULT 0.0,
    standard_allowance REAL DEFAULT 0.0,
    performance_bonus REAL DEFAULT 0.0,
    leave_travel_allowance REAL DEFAULT 0.0,
    fixed_allowance REAL DEFAULT 0.0,
    pf_employee REAL DEFAULT 0.0,
    pf_employer REAL DEFAULT 0.0,
    professional_tax REAL DEFAULT 200.0
);

-- Seed leave types
INSERT INTO leave_types (name, days_allowed) VALUES ('Paid Time Off', 24);
INSERT INTO leave_types (name, days_allowed) VALUES ('Sick Leave', 7);
INSERT INTO leave_types (name, days_allowed) VALUES ('Unpaid Leave', 12);
