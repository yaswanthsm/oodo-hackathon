from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import User, EmployeeProfile
from ..schemas import ProfileOut, ProfileUpdate, AdminProfileUpdate, UserOut
from ..security import get_current_user, require_admin

router = APIRouter(prefix="/api/employees", tags=["employees"])


def get_or_create_profile(db: Session, user: User) -> EmployeeProfile:
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == user.id).first()
    if profile:
        return profile

    profile = EmployeeProfile(user_id=user.id, date_of_joining=date.today())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/", response_model=list[UserOut])
def list_employees(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role in ("admin", "hr"):
        users = db.query(User).filter(User.company_id == current_user.company_id, User.is_active == True).all()
    else:
        users = db.query(User).filter(User.id == current_user.id).all()
    return [UserOut.model_validate(u) for u in users]


@router.get("/me/profile", response_model=ProfileOut)
def get_my_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = get_or_create_profile(db, current_user)
    return ProfileOut(user=UserOut.model_validate(current_user), **profile.__dict__)


@router.get("/{user_id}/profile", response_model=ProfileOut)
def get_employee_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("admin", "hr") and current_user.id != user_id:
        raise HTTPException(403, "Access denied")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Employee not found")
    if user.company_id != current_user.company_id:
        raise HTTPException(403, "Access denied")

    profile = get_or_create_profile(db, user)

    return ProfileOut(user=UserOut.model_validate(user), **profile.__dict__)


@router.put("/me/profile", response_model=ProfileOut)
def update_my_profile(
    body: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(404, "Profile not found")

    profile_fields = {"address"}
    for field, value in body.model_dump(exclude_unset=True).items():
        if field in profile_fields:
            setattr(profile, field, value)

    if body.phone is not None:
        current_user.phone = body.phone
    if body.profile_picture is not None:
        current_user.profile_picture = body.profile_picture

    db.commit()
    db.refresh(profile)
    db.refresh(current_user)
    return ProfileOut(user=UserOut.model_validate(current_user), **profile.__dict__)


@router.put("/{user_id}/profile", response_model=ProfileOut)
def admin_update_employee(
    user_id: int,
    body: AdminProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Employee not found")
    if user.company_id != current_user.company_id:
        raise HTTPException(403, "Access denied")

    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == user_id).first()

    for field, value in body.model_dump(exclude_unset=True).items():
        if hasattr(user, field):
            setattr(user, field, value)
        elif profile and hasattr(profile, field):
            setattr(profile, field, value)

    db.commit()
    db.refresh(user)
    if profile:
        db.refresh(profile)

    return ProfileOut(user=UserOut.model_validate(user), **(profile.__dict__ if profile else {}))


@router.delete("/{user_id}")
def deactivate_employee(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Employee not found")
    if user.company_id != current_user.company_id:
        raise HTTPException(403, "Access denied")
    if user.id == current_user.id:
        raise HTTPException(400, "Cannot deactivate yourself")

    user.is_active = False
    db.commit()
    return {"message": "Employee deactivated"}
