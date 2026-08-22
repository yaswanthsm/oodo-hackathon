from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import auth, employees, attendance, leaves, payroll
from .models import LeaveType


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
