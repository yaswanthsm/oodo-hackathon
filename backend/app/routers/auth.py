from datetime import date
import re
import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models import Company, User, EmployeeProfile, SalaryStructure
from ..schemas import (
    ChangePasswordRequest,
    CompanySignup,
    EmployeeCreate,
    EmployeeCreateResponse,
    EmailVerification,
    LoginRequest,
    SignupResponse,
    TokenResponse,
    UserOut,
)
from ..security import (
    hash_password, verify_password, create_access_token,
    generate_login_id, generate_temp_password, get_current_user, require_company_admin,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def validate_password(password: str):
    if not re.search(r"[A-Z]", password) or not re.search(r"[a-z]", password) or not re.search(r"\d", password) or not re.search(r"[^A-Za-z0-9]", password):
        raise HTTPException(400, "Password must include uppercase, lowercase, number, and special character")


def _company_code(name: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", name.upper())
    if len(words) >= 2:
        return "".join(word[0] for word in words)[:10]
    return (words[0][:2] if words else "CO").upper()


def _next_serial(db: Session, company_id: int, year: int) -> int:
    users = (
        db.query(User)
        .filter(User.company_id == company_id)
        .filter(func.strftime("%Y", User.created_at) == str(year))
        .order_by(User.id.desc())
        .all()
    )
    serials = []
    for user in users:
        match = re.search(r"(\d{4})$", user.login_id or "")
        if match:
            serials.append(int(match.group(1)))
    return max(serials, default=0) + 1


def calculate_salary_components(monthly_wage: float) -> dict:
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
    }


@router.post("/signup", response_model=SignupResponse)
def company_signup(body: CompanySignup, db: Session = Depends(get_db)):
    validate_password(body.password)
    if body.password != body.confirm_password:
        raise HTTPException(400, "Passwords do not match")
    if db.query(User).filter(User.email == body.email.lower()).first():
        raise HTTPException(400, "Email already registered")

    base_code = _company_code(body.company_name)
    company_code = base_code
    suffix = 1
    while db.query(Company).filter(Company.code == company_code).first():
        suffix += 1
        company_code = f"{base_code[:8]}{suffix}"

    company = Company(name=body.company_name, code=company_code, logo_url=body.logo_url)
    db.add(company)
    db.flush()

    year = date.today().year
    name_parts = body.name.split()
    first_name = name_parts[0]
    last_name = name_parts[-1] if len(name_parts) > 1 else "Admin"
    login_id = generate_login_id(company.code, first_name, last_name, year, 1)
    if db.query(User).filter(User.login_id == login_id).first():
        raise HTTPException(400, "Generated Login ID already exists")

    user = User(
        login_id=login_id,
        company_id=company.id,
        email=body.email.lower(),
        password_hash=hash_password(body.password),
        first_name=first_name,
        last_name=last_name,
        phone=body.phone,
        role="admin",
        email_verified=False,
        verification_token=secrets.token_urlsafe(32),
    )
    db.add(user)
    db.flush()

    today = date.today()
    profile = EmployeeProfile(user_id=user.id, date_of_joining=today, department="Management", designation="Admin")
    db.add(profile)
    db.commit()
    db.refresh(user)

    return SignupResponse(message="Registration successful. Verify your email before signing in.", email=user.email, verification_token=user.verification_token)


@router.post("/verify-email")
def verify_email(body: EmailVerification, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower(), User.verification_token == body.token).first()
    if not user:
        raise HTTPException(400, "Invalid verification details")
    user.email_verified = True
    user.verification_token = None
    db.commit()
    return {"message": "Email verified successfully"}


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    identifier = body.identifier.strip().lower()
    user = db.query(User).filter(
        (User.email == identifier) | (User.login_id == body.identifier.strip().upper())
    ).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    if not user.is_active:
        raise HTTPException(403, "Account deactivated")
    if not user.email_verified:
        raise HTTPException(403, "Please verify your email before signing in")

    token = create_access_token(user.id)
    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user),
    )


@router.post("/create-employee", response_model=EmployeeCreateResponse)
def create_employee(
    body: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_company_admin),
):
    if db.query(User).filter(User.email == body.email.lower()).first():
        raise HTTPException(400, "Email already registered")

    year = date.today().year
    serial = _next_serial(db, current_user.company_id, year)
    temp_password = generate_temp_password()
    login_id = generate_login_id(
        current_user.company.code,
        body.first_name,
        body.last_name,
        year,
        serial,
    )

    user = User(
        login_id=login_id,
        company_id=current_user.company_id,
        email=body.email.lower(),
        password_hash=hash_password(temp_password),
        first_name=body.first_name,
        last_name=body.last_name,
        phone=body.phone,
        role=body.role,
        must_change_password=True,
    )
    db.add(user)
    db.flush()

    profile = EmployeeProfile(
        user_id=user.id,
        date_of_joining=body.date_of_joining,
        department=body.department,
        designation=body.designation,
        manager_id=body.manager_id,
    )
    db.add(profile)

    if body.monthly_wage and body.monthly_wage > 0:
        salary_data = calculate_salary_components(body.monthly_wage)
        salary = SalaryStructure(user_id=user.id, **salary_data)
        db.add(salary)

    db.commit()
    db.refresh(user)

    print(f"\n{'='*50}")
    print(f"Employee Created: {body.first_name} {body.last_name}")
    print(f"Login ID: {login_id}")
    print(f"Email: {body.email}")
    print(f"Temp Password: {temp_password}")
    print(f"{'='*50}\n")

    return EmployeeCreateResponse(
        user=UserOut.model_validate(user),
        login_id=login_id,
        temp_password=temp_password,
    )


@router.post("/change-password")
def change_password(
    body: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(body.current_password, current_user.password_hash):
        raise HTTPException(401, "Current password is incorrect")
    if body.new_password != body.confirm_password:
        raise HTTPException(400, "Passwords do not match")
    validate_password(body.new_password)
    current_user.password_hash = hash_password(body.new_password)
    current_user.must_change_password = False
    db.commit()
    return {"message": "Password changed successfully"}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
