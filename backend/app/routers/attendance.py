from datetime import date, datetime, time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import extract

from ..database import get_db
from ..models import User, Attendance
from ..schemas import CheckInResponse, CheckOutResponse, AttendanceRecord, AttendanceSummary
from ..security import get_current_user, require_admin

router = APIRouter(prefix="/api/attendance", tags=["attendance"])


@router.post("/checkin", response_model=CheckInResponse)
def check_in(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()
    existing = db.query(Attendance).filter(
        Attendance.user_id == current_user.id, Attendance.date == today
    ).first()
    if existing and existing.check_in:
        raise HTTPException(400, "Already checked in today")
    now = datetime.now().time()
    if existing:
        existing.check_in = now
        existing.status = "present"
    else:
        db.add(Attendance(user_id=current_user.id, date=today, check_in=now, status="present"))
    db.commit()
    return CheckInResponse(message="Checked in successfully", check_in_time=now.strftime("%H:%M:%S"), status="present")


@router.post("/checkout", response_model=CheckOutResponse)
def check_out(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()
    record = db.query(Attendance).filter(
        Attendance.user_id == current_user.id, Attendance.date == today
    ).first()
    if not record or not record.check_in:
        raise HTTPException(400, "No check-in found for today")
    if record.check_out:
        raise HTTPException(400, "Already checked out today")
    now = datetime.now().time()
    record.check_out = now
    check_in_dt = datetime.combine(today, record.check_in)
    check_out_dt = datetime.combine(today, now)
    work_hours = round((check_out_dt - check_in_dt).total_seconds() / 3600, 2)
    record.work_hours = work_hours
    record.extra_hours = max(0, work_hours - 8)
    db.commit()
    return CheckOutResponse(message="Checked out successfully", check_out_time=now.strftime("%H:%M:%S"), work_hours=work_hours)


@router.get("/today")
def get_today_attendance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(Attendance).filter(
        Attendance.user_id == current_user.id, Attendance.date == date.today()
    ).first()
    if not record:
        return None
    return {
        "id": record.id, "date": record.date,
        "check_in": record.check_in.strftime("%H:%M:%S") if record.check_in else None,
        "check_out": record.check_out.strftime("%H:%M:%S") if record.check_out else None,
        "status": record.status, "work_hours": record.work_hours, "extra_hours": record.extra_hours,
    }


@router.get("/my")
def get_my_attendance(month: int = None, year: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Attendance).filter(Attendance.user_id == current_user.id)
    if month and year:
        query = query.filter(extract("month", Attendance.date) == month, extract("year", Attendance.date) == year)
    records = query.order_by(Attendance.date.desc()).limit(31).all()
    return [
        {"id": r.id, "date": r.date, "check_in": r.check_in.strftime("%H:%M:%S") if r.check_in else None,
         "check_out": r.check_out.strftime("%H:%M:%S") if r.check_out else None,
         "status": r.status, "work_hours": r.work_hours, "extra_hours": r.extra_hours}
        for r in records
    ]


@router.get("/my/summary")
def get_my_summary(month: int = None, year: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Attendance).filter(Attendance.user_id == current_user.id)
    if month and year:
        query = query.filter(extract("month", Attendance.date) == month, extract("year", Attendance.date) == year)
    records = query.all()
    return {
        "days_present": sum(1 for r in records if r.status == "present"),
        "days_absent": sum(1 for r in records if r.status == "absent"),
        "days_leave": sum(1 for r in records if r.status == "leave"),
        "total_work_hours": round(sum(r.work_hours for r in records), 2),
    }


@router.get("/all")
def get_all_attendance(user_id: int = None, date_str: str = None, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    company_user_ids = [u.id for u in db.query(User.id).filter(User.company_id == current_user.company_id).all()]
    query = db.query(Attendance).filter(Attendance.user_id.in_(company_user_ids))
    if user_id:
        query = query.filter(Attendance.user_id == user_id)
    if date_str:
        query = query.filter(Attendance.date == date_str)
    records = query.order_by(Attendance.date.desc()).limit(100).all()
    return [
        {"id": r.id, "user_id": r.user_id, "date": r.date,
         "check_in": r.check_in.strftime("%H:%M:%S") if r.check_in else None,
         "check_out": r.check_out.strftime("%H:%M:%S") if r.check_out else None,
         "status": r.status, "work_hours": r.work_hours, "extra_hours": r.extra_hours}
        for r in records
    ]


@router.put("/{user_id}/status")
def update_attendance_status(user_id: int, date_str: str, status: str, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    if status not in ("present", "absent", "half_day", "leave"):
        raise HTTPException(400, "Invalid status")
    employee = db.query(User).filter(User.id == user_id).first()
    if not employee or employee.company_id != current_user.company_id:
        raise HTTPException(403, "Access denied")
    attendance_date = date.fromisoformat(date_str)
    record = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date == attendance_date).first()
    if record:
        record.status = status
    else:
        db.add(Attendance(user_id=user_id, date=attendance_date, status=status))
    db.commit()
    return {"message": f"Attendance updated to {status}"}
