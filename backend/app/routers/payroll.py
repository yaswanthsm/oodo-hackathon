from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, SalaryStructure
from ..schemas import SalaryOut, SalaryUpdate
from ..security import get_current_user, require_admin

router = APIRouter(prefix="/api/payroll", tags=["payroll"])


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


def salary_to_out(s: SalaryStructure) -> SalaryOut:
    total_earnings = s.basic_salary + s.house_rent_allowance + s.standard_allowance + s.performance_bonus + s.leave_travel_allowance + s.fixed_allowance
    total_deductions = s.pf_employee + s.professional_tax
    return SalaryOut(
        monthly_wage=s.monthly_wage, yearly_wage=s.yearly_wage,
        basic_salary=s.basic_salary, house_rent_allowance=s.house_rent_allowance,
        standard_allowance=s.standard_allowance, performance_bonus=s.performance_bonus,
        leave_travel_allowance=s.leave_travel_allowance, fixed_allowance=s.fixed_allowance,
        pf_employee=s.pf_employee, pf_employer=s.pf_employer,
        professional_tax=s.professional_tax, net_salary=round(total_earnings - total_deductions, 2),
        working_days_per_week=s.working_days_per_week, break_time_hours=s.break_time_hours,
    )


@router.get("/me", response_model=SalaryOut)
def get_my_salary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == current_user.id).first()
    if not salary:
        raise HTTPException(404, "Salary not configured")
    return salary_to_out(salary)


@router.get("/{user_id}", response_model=SalaryOut)
def get_employee_salary(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    employee = db.query(User).filter(User.id == user_id).first()
    if not employee or employee.company_id != current_user.company_id or employee.role == "admin":
        raise HTTPException(403, "Access denied")
    salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == user_id).first()
    if not salary:
        raise HTTPException(404, "Salary not configured")
    return salary_to_out(salary)


@router.put("/{user_id}", response_model=SalaryOut)
def update_salary(user_id: int, body: SalaryUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    employee = db.query(User).filter(User.id == user_id).first()
    if not employee or employee.company_id != current_user.company_id or employee.role == "admin":
        raise HTTPException(403, "Access denied")
    salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == user_id).first()
    components = calculate_salary_components(body.monthly_wage)
    components["working_days_per_week"] = body.working_days_per_week
    components["break_time_hours"] = body.break_time_hours
    if salary:
        for k, v in components.items():
            setattr(salary, k, v)
    else:
        salary = SalaryStructure(user_id=user_id, **components)
        db.add(salary)
    db.commit()
    db.refresh(salary)
    return salary_to_out(salary)


@router.get("/all/list")
def get_all_salaries(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    users = db.query(User).filter(
        User.company_id == current_user.company_id,
        User.is_active == True,
        User.role != "admin",
    ).all()
    result = []
    for user in users:
        salary = db.query(SalaryStructure).filter(SalaryStructure.user_id == user.id).first()
        result.append({
            "employee": f"{user.first_name} {user.last_name}",
            "login_id": user.login_id,
            "user_id": user.id,
            "salary": salary_to_out(salary).model_dump() if salary else None,
        })
    return result
