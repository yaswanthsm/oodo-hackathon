from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, LeaveRequest, LeaveType
from ..schemas import LeaveApply, LeaveOut, LeaveAction, LeaveTypeOut
from ..security import get_current_user, require_admin

router = APIRouter(prefix="/api/leaves", tags=["leaves"])


@router.get("/types", response_model=list[LeaveTypeOut])
def get_leave_types(db: Session = Depends(get_db)):
    return db.query(LeaveType).all()


@router.post("/apply", response_model=LeaveOut)
def apply_leave(body: LeaveApply, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lt = db.query(LeaveType).filter(LeaveType.id == body.leave_type_id).first()
    if not lt:
        raise HTTPException(400, "Invalid leave type")
    if body.end_date < body.start_date:
        raise HTTPException(400, "End date must be on or after start date")
    requested_days = (body.end_date - body.start_date).days + 1

    leave = LeaveRequest(
        user_id=current_user.id, leave_type_id=body.leave_type_id,
        start_date=body.start_date, end_date=body.end_date, days=requested_days,
        remarks=body.remarks, attachment_url=body.attachment_url,
    )
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return _leave_out(leave, current_user, lt)


@router.get("/my", response_model=list[LeaveOut])
def get_my_leaves(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    leaves = db.query(LeaveRequest).filter(LeaveRequest.user_id == current_user.id).order_by(LeaveRequest.created_at.desc()).all()
    return [_leave_out(l, current_user, l.leave_type) for l in leaves]


@router.get("/all", response_model=list[LeaveOut])
def get_all_leaves(status: str = None, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    company_user_ids = [u.id for u in db.query(User.id).filter(User.company_id == current_user.company_id).all()]
    query = db.query(LeaveRequest).filter(LeaveRequest.user_id.in_(company_user_ids))
    if status:
        query = query.filter(LeaveRequest.status == status)
    leaves = query.order_by(LeaveRequest.created_at.desc()).all()
    result = []
    for l in leaves:
        user = db.query(User).filter(User.id == l.user_id).first()
        emp_name = f"{user.first_name} {user.last_name}" if user else ""
        result.append(LeaveOut(
            id=l.id, user_id=l.user_id, employee_name=emp_name,
            leave_type=l.leave_type.name if l.leave_type else "",
            start_date=l.start_date, end_date=l.end_date, days=l.days,
            remarks=l.remarks, status=l.status, approval_comment=l.approval_comment,
            created_at=l.created_at,
        ))
    return result


@router.put("/{leave_id}/action", response_model=LeaveOut)
def approve_reject_leave(
    leave_id: int, body: LeaveAction,
    db: Session = Depends(get_db), current_user: User = Depends(require_admin),
):
    if body.action not in ("approve", "reject"):
        raise HTTPException(400, "Action must be 'approve' or 'reject'")
    leave = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(404, "Leave request not found")
    if leave.status != "pending":
        raise HTTPException(400, "Leave already processed")

    leave.status = "approved" if body.action == "approve" else "rejected"
    leave.approved_by = current_user.id
    leave.approval_comment = body.comment.strip() or (
        "Approved after reviewing the leave request."
        if body.action == "approve"
        else "Rejected after reviewing staffing availability."
    )
    db.commit()
    db.refresh(leave)

    user = db.query(User).filter(User.id == leave.user_id).first()
    emp_name = f"{user.first_name} {user.last_name}" if user else ""
    return LeaveOut(
        id=leave.id, user_id=leave.user_id, employee_name=emp_name,
        leave_type=leave.leave_type.name if leave.leave_type else "",
        start_date=leave.start_date, end_date=leave.end_date, days=leave.days,
        remarks=leave.remarks, status=leave.status, approval_comment=leave.approval_comment,
        created_at=leave.created_at,
    )


def _leave_out(leave, user, leave_type):
    return LeaveOut(
        id=leave.id, user_id=leave.user_id,
        employee_name=f"{user.first_name} {user.last_name}",
        leave_type=leave_type.name if leave_type else "",
        start_date=leave.start_date, end_date=leave.end_date, days=leave.days,
        remarks=leave.remarks, status=leave.status, approval_comment=leave.approval_comment,
        created_at=leave.created_at,
    )
