from contextlib import asynccontextmanager
from datetime import date, time, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import auth, employees, attendance, leaves, payroll
from .models import Attendance, Company, EmployeeProfile, LeaveRequest, LeaveType, SalaryStructure, User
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


def seed_demo_company_and_admin():
    db = SessionLocal()
    try:
        company = db.query(Company).filter(Company.code == "NXR").first()
        if not company:
            company = Company(name="Nexora AI Demo Company", code="NXR")
            db.add(company)
            db.flush()

        admin = db.query(User).filter(User.email == "demo@nexora.ai").first()
        if not admin:
            admin = User(email="demo@nexora.ai", company_id=company.id, role="admin")
            db.add(admin)

        admin.login_id = "NXRDEAD20260001"
        admin.password_hash = hash_password("Demo@12345")
        admin.company_id = company.id
        admin.first_name = "Demo"
        admin.last_name = "Admin"
        admin.phone = "+91 90000 10000"
        admin.role = "admin"
        admin.profile_picture = ""
        admin.is_active = True
        admin.email_verified = True
        admin.must_change_password = False

        db.flush()
        profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == admin.id).first()
        if not profile:
            profile = EmployeeProfile(user_id=admin.id, date_of_joining=date(2026, 1, 1))
            db.add(profile)
        profile.department = "Management"
        profile.designation = "People Operations Lead"
        profile.location = "Bengaluru"
        profile.date_of_joining = date(2026, 1, 1)
        profile.date_of_birth = date(1990, 4, 12)
        profile.gender = "Female"
        profile.marital_status = "Married"
        profile.address = "14 Nexora Tower, Indiranagar, Bengaluru"
        profile.bank_name = "HDFC Bank"
        profile.account_number = "5012001999"
        profile.ifsc_code = "HDFC0001999"
        profile.pan_number = "NXRPA1234A"
        profile.documents = "https://example.com/nexora/NXRDEAD20260001/admin-id.pdf, https://example.com/nexora/NXRDEAD20260001/appointment-letter.pdf"

        db.commit()
    finally:
        db.close()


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
        company = db.query(Company).filter(Company.code == "NXR").first()
        if not company:
            return

        password_hash = hash_password("Worker@12345")
        for index, worker in enumerate(workers, start=1):
            first_name, last_name, department, designation, location, dob, gender, marital_status, address, bank_name, account_number, ifsc_code, pan_number, monthly_wage = worker
            email = f"worker{index:02d}@nexora.ai"
            login_id = f"NXR{first_name[:2].upper()}{last_name[:2].upper()}2026{index + 1:04d}"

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
            profile.documents = f"https://example.com/nexora/{login_id}/aadhaar.pdf, https://example.com/nexora/{login_id}/offer-letter.pdf"

            salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == user.id).first()
            components = salary_components(monthly_wage)
            if not salary:
                salary = SalaryStructure(user_id=user.id, **components)
                db.add(salary)
            else:
                for field, value in components.items():
                    setattr(salary, field, value)

        legacy_worker = db.query(User).filter(User.email.in_(("worker@dayflow.com", "worker@nexora.ai"))).first()
        if legacy_worker:
            legacy_worker.is_active = False

        db.commit()
    finally:
        db.close()


def seed_demo_activity():
    db = SessionLocal()
    try:
        company = db.query(Company).filter(Company.code == "NXR").first()
        if not company:
            return

        users = (
            db.query(User)
            .filter(User.company_id == company.id, User.is_active == True)
            .order_by(User.id)
            .all()
        )
        leave_types = db.query(LeaveType).order_by(LeaveType.id).all()
        if not users or not leave_types:
            return

        today = date.today()
        for user_index, user in enumerate(users):
            for days_ago in range(13, -1, -1):
                record_date = today - timedelta(days=days_ago)
                existing = db.query(Attendance).filter(
                    Attendance.user_id == user.id,
                    Attendance.date == record_date,
                ).first()
                if existing:
                    continue

                if record_date.weekday() == 6:
                    status = "absent"
                    check_in = None
                    check_out = None
                    work_hours = 0.0
                elif (days_ago + user_index) % 9 == 0:
                    status = "leave"
                    check_in = None
                    check_out = None
                    work_hours = 0.0
                elif (days_ago + user_index) % 11 == 0:
                    status = "half_day"
                    check_in = time(9 + (user_index % 2), 30)
                    check_out = time(13 + (user_index % 2), 45)
                    work_hours = 4.25
                else:
                    status = "present"
                    check_in = time(9 + (user_index % 3), (user_index * 7) % 30)
                    check_out = time(18, (user_index * 5) % 30)
                    start_minutes = check_in.hour * 60 + check_in.minute
                    end_minutes = check_out.hour * 60 + check_out.minute
                    work_hours = round((end_minutes - start_minutes) / 60, 2)

                db.add(Attendance(
                    user_id=user.id,
                    date=record_date,
                    check_in=check_in,
                    check_out=check_out,
                    status=status,
                    work_hours=work_hours,
                    extra_hours=max(0, round(work_hours - 8, 2)),
                ))

            if db.query(LeaveRequest).filter(LeaveRequest.user_id == user.id).count() > 0:
                continue

            leave_length = (user_index % 3) + 1
            start_date = today - timedelta(days=21 - user_index)
            end_date = start_date + timedelta(days=leave_length - 1)
            leave_type = leave_types[user_index % len(leave_types)]
            status = ["approved", "pending", "rejected"][user_index % 3]
            approved_by = users[0].id if status != "pending" else None
            approval_comment = {
                "approved": "Approved after reviewing the leave request.",
                "rejected": "Rejected due to staffing availability.",
            }.get(status, "")

            db.add(LeaveRequest(
                user_id=user.id,
                leave_type_id=leave_type.id,
                start_date=start_date,
                end_date=end_date,
                days=leave_length,
                remarks=f"{leave_type.name} leave for {leave_length} day{'s' if leave_length != 1 else ''}.",
                status=status,
                approved_by=approved_by,
                approval_comment=approval_comment,
            ))

        db.commit()
    finally:
        db.close()


def normalize_demo_approval_comments():
    replacements = {
        "Approved for demo history.": "Approved after reviewing the leave request.",
        "Rejected for demo history.": "Rejected due to staffing availability.",
    }
    db = SessionLocal()
    try:
        for old_comment, new_comment in replacements.items():
            db.query(LeaveRequest).filter(
                LeaveRequest.approval_comment == old_comment
            ).update({"approval_comment": new_comment})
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
    seed_demo_company_and_admin()
    seed_demo_workers()
    seed_demo_activity()
    normalize_demo_approval_comments()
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
