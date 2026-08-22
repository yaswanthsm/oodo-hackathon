from contextlib import asynccontextmanager
from datetime import date
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import auth, employees, attendance, leaves, payroll
from .models import Company, EmployeeProfile, LeaveType, SalaryStructure, User
from .security import hash_password


def seed_leave_types():
    db = SessionLocal()
    try:
        existing_names = {leave_type.name for leave_type in db.query(LeaveType).all()}
        legacy_names = {
            "Paid Time Off": "Paid",
            "Sick Leave": "Sick",
            "Unpaid Leave": "Unpaid",
        }
        for old_name, new_name in legacy_names.items():
            leave_type = db.query(LeaveType).filter(LeaveType.name == old_name).first()
            if leave_type and new_name not in existing_names:
                leave_type.name = new_name
                existing_names.add(new_name)
        if db.query(LeaveType).count() == 0:
            db.add(LeaveType(name="Paid", days_allowed=24))
            db.add(LeaveType(name="Sick", days_allowed=7))
            db.add(LeaveType(name="Unpaid", days_allowed=12))
        db.commit()
    finally:
        db.close()


def salary_components(monthly_wage: float) -> dict:
    basic = monthly_wage * 0.50
    hra = basic * 0.50
    return {
        "monthly_wage": monthly_wage,
        "yearly_wage": monthly_wage * 12,
        "basic_salary": round(basic, 2),
        "house_rent_allowance": round(hra, 2),
        "standard_allowance": round(monthly_wage * 0.0167, 2),
        "performance_bonus": round(monthly_wage * 0.0833, 2),
        "leave_travel_allowance": round(monthly_wage * 0.0833, 2),
        "fixed_allowance": round(monthly_wage * 0.1667, 2),
        "pf_employee": round(basic * 0.12, 2),
        "pf_employer": round(basic * 0.12, 2),
        "professional_tax": 200.00,
        "working_days_per_week": 5,
        "break_time_hours": 1.0,
    }


def seed_demo_workers():
    workers = [
        ("Aarav", "Mehta", "Engineering", "Frontend Engineer", "Bengaluru", "1997-03-14", "Male", "Single", "12 Green Avenue, Bengaluru", "HDFC Bank", "5012001001", "HDFC0001201", "ABCDE1234A", 72000),
        ("Isha", "Nair", "Engineering", "Backend Engineer", "Kochi", "1996-07-22", "Female", "Single", "44 Lake View Road, Kochi", "ICICI Bank", "5012001002", "ICIC0001202", "BCDEF2345B", 76000),
        ("Rohan", "Kapoor", "Product", "Product Analyst", "Mumbai", "1995-11-09", "Male", "Married", "8 Sunrise Apartments, Mumbai", "Axis Bank", "5012001003", "UTIB0001203", "CDEFG3456C", 68000),
        ("Meera", "Sharma", "People Ops", "HR Associate", "Delhi", "1998-01-18", "Female", "Single", "21 Ashoka Street, Delhi", "State Bank of India", "5012001004", "SBIN0001204", "DEFGH4567D", 54000),
        ("Kabir", "Singh", "Design", "UI Designer", "Pune", "1997-05-26", "Male", "Single", "6 Orchid Lane, Pune", "Kotak Mahindra Bank", "5012001005", "KKBK0001205", "EFGHI5678E", 64000),
        ("Ananya", "Rao", "Finance", "Accounts Executive", "Hyderabad", "1994-09-12", "Female", "Married", "31 Pearl Residency, Hyderabad", "HDFC Bank", "5012001006", "HDFC0001206", "FGHIJ6789F", 61000),
        ("Vikram", "Joshi", "Sales", "Sales Executive", "Ahmedabad", "1993-12-04", "Male", "Married", "17 Market Road, Ahmedabad", "ICICI Bank", "5012001007", "ICIC0001207", "GHIJK7890G", 59000),
        ("Priya", "Menon", "Customer Success", "Support Specialist", "Chennai", "1999-04-30", "Female", "Single", "90 Marina Cross Street, Chennai", "Axis Bank", "5012001008", "UTIB0001208", "HIJKL8901H", 52000),
        ("Arjun", "Patel", "Operations", "Operations Coordinator", "Surat", "1996-02-17", "Male", "Single", "55 Textile Park Road, Surat", "State Bank of India", "5012001009", "SBIN0001209", "IJKLM9012I", 56000),
        ("Nisha", "Verma", "Marketing", "Content Strategist", "Jaipur", "1995-08-07", "Female", "Married", "19 Pink City Enclave, Jaipur", "Kotak Mahindra Bank", "5012001010", "KKBK0001210", "JKLMN0123J", 62000),
        ("Dev", "Malhotra", "Engineering", "QA Engineer", "Noida", "1998-10-21", "Male", "Single", "73 Sector 62, Noida", "HDFC Bank", "5012001011", "HDFC0001211", "KLMNO1234K", 58000),
        ("Tara", "Iyer", "Data", "Data Analyst", "Bengaluru", "1997-06-02", "Female", "Single", "28 Cubbon Park Road, Bengaluru", "ICICI Bank", "5012001012", "ICIC0001212", "LMNOP2345L", 70000),
    ]

    db = SessionLocal()
    try:
        company = db.query(Company).filter(Company.code == "DFL").first()
        if not company:
            return

        password_hash = hash_password("Worker@12345")
        for index, worker in enumerate(workers, start=1):
            first_name, last_name, department, designation, location, dob, gender, marital_status, address, bank_name, account_number, ifsc_code, pan_number, monthly_wage = worker
            email = f"worker{index:02d}@dayflow.com"
            login_id = f"DFL{first_name[:2].upper()}{last_name[:2].upper()}2026{index + 1:04d}"

            user = db.query(User).filter(User.email == email).first()
            if not user:
                user = User(email=email, password_hash=password_hash, company_id=company.id, role="employee")
                db.add(user)

            user.login_id = login_id
            user.first_name = first_name
            user.last_name = last_name
            user.phone = f"+91 90000 10{index:02d}"
            user.profile_picture = ""
            user.is_active = True
            user.email_verified = True
            user.must_change_password = False

            db.flush()
            profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == user.id).first()
            if not profile:
                profile = EmployeeProfile(user_id=user.id, date_of_joining=date(2026, 1, 5))
                db.add(profile)

            profile.date_of_birth = date.fromisoformat(dob)
            profile.gender = gender
            profile.address = address
            profile.marital_status = marital_status
            profile.date_of_joining = date(2026, 1, 5)
            profile.department = department
            profile.designation = designation
            profile.manager_id = None
            profile.location = location
            profile.bank_name = bank_name
            profile.account_number = account_number
            profile.ifsc_code = ifsc_code
            profile.pan_number = pan_number
            profile.documents = f"https://example.com/dayflow/{login_id}/aadhaar.pdf, https://example.com/dayflow/{login_id}/offer-letter.pdf"

            salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == user.id).first()
            components = salary_components(monthly_wage)
            if not salary:
                salary = SalaryStructure(user_id=user.id, **components)
                db.add(salary)
            else:
                for field, value in components.items():
                    setattr(salary, field, value)

        legacy_worker = db.query(User).filter(User.email == "worker@dayflow.com").first()
        if legacy_worker:
            legacy_worker.is_active = False

        db.commit()
    finally:
        db.close()


def migrate_auth_columns():
    columns = {column["name"] for column in inspect(engine).get_columns("users")}
    with engine.begin() as connection:
        if "email_verified" not in columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN email_verified BOOLEAN DEFAULT 1"))
        if "verification_token" not in columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN verification_token VARCHAR(128)"))
        if "must_change_password" not in columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN must_change_password BOOLEAN DEFAULT 0"))
    company_columns = {column["name"] for column in inspect(engine).get_columns("companies")}
    with engine.begin() as connection:
        if "logo_url" not in company_columns:
            connection.execute(text("ALTER TABLE companies ADD COLUMN logo_url TEXT DEFAULT ''"))
    profile_columns = {column["name"] for column in inspect(engine).get_columns("employee_profiles")}
    with engine.begin() as connection:
        if "documents" not in profile_columns:
            connection.execute(text("ALTER TABLE employee_profiles ADD COLUMN documents TEXT DEFAULT ''"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    migrate_auth_columns()
    seed_leave_types()
    seed_demo_workers()
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(attendance.router)
app.include_router(leaves.router)
app.include_router(payroll.router)


@app.get("/")
def root():
    return {"app": settings.APP_NAME, "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
