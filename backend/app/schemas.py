from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ValidationInfo, field_validator


# ---------- Auth ----------
class CompanySignup(BaseModel):
    company_name: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str = ""
    password: str = Field(min_length=8)
    confirm_password: str = Field(min_length=8)
    logo_url: str = ""


class EmailVerification(BaseModel):
    email: EmailStr
    token: str = Field(min_length=1)


class SignupResponse(BaseModel):
    message: str
    email: EmailStr
    verification_token: str


class EmployeeCreate(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    email: EmailStr
    phone: str = ""
    role: str = "employee"
    department: str = ""
    designation: str = ""
    date_of_joining: date
    manager_id: Optional[int] = None
    monthly_wage: Optional[float] = None


class EmployeeCreateResponse(BaseModel):
    user: "UserOut"
    login_id: str
    temp_password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)
    confirm_password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1)
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: int
    login_id: str
    email: str
    first_name: str
    last_name: str
    phone: str = ""
    role: str
    company_id: Optional[int] = None
    is_active: bool = True
    profile_picture: str = ""
    must_change_password: bool = False
    company_name: str = ""
    company_logo_url: str = ""

    @field_validator("phone", "profile_picture", "company_name", "company_logo_url", mode="before")
    @classmethod
    def empty_string_for_null(cls, value):
        return "" if value is None else value

    @field_validator("is_active", "must_change_password", mode="before")
    @classmethod
    def default_bool_for_null(cls, value, info: ValidationInfo):
        if value is not None:
            return value
        return True if info.field_name == "is_active" else False

    class Config:
        from_attributes = True


# ---------- Employee Profile ----------
class ProfileOut(BaseModel):
    user: UserOut
    date_of_birth: Optional[date] = None
    gender: str = ""
    address: str = ""
    marital_status: str = ""
    date_of_joining: date
    department: str = ""
    designation: str = ""
    location: str = ""
    bank_name: str = ""
    account_number: str = ""
    ifsc_code: str = ""
    pan_number: str = ""
    documents: str = ""

    @field_validator(
        "gender",
        "address",
        "marital_status",
        "department",
        "designation",
        "location",
        "bank_name",
        "account_number",
        "ifsc_code",
        "pan_number",
        "documents",
        mode="before",
    )
    @classmethod
    def empty_string_for_null(cls, value):
        return "" if value is None else value

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    phone: Optional[str] = None
    address: Optional[str] = None
    profile_picture: Optional[str] = None


class AdminProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    manager_id: Optional[int] = None
    location: Optional[str] = None
    is_active: Optional[bool] = None
    date_of_joining: Optional[date] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    address: Optional[str] = None
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc_code: Optional[str] = None
    pan_number: Optional[str] = None
    documents: Optional[str] = None
    profile_picture: Optional[str] = None


# ---------- Attendance ----------
class CheckInResponse(BaseModel):
    message: str
    check_in_time: str
    status: str


class CheckOutResponse(BaseModel):
    message: str
    check_out_time: str
    work_hours: float


class AttendanceRecord(BaseModel):
    id: int
    date: date
    check_in: Optional[str] = None
    check_out: Optional[str] = None
    status: str
    work_hours: float
    extra_hours: float

    class Config:
        from_attributes = True


class AttendanceSummary(BaseModel):
    days_present: int = 0
    days_absent: int = 0
    days_leave: int = 0
    total_work_hours: float = 0.0


# ---------- Leave ----------
class LeaveApply(BaseModel):
    leave_type_id: int
    start_date: date
    end_date: date
    days: Optional[int] = Field(default=None, ge=1)
    remarks: str = ""
    attachment_url: str = ""


class LeaveOut(BaseModel):
    id: int
    user_id: int
    employee_name: str = ""
    leave_type: str = ""
    start_date: date
    end_date: date
    days: int
    remarks: str
    status: str
    approval_comment: str = ""
    created_at: datetime

    class Config:
        from_attributes = True


class LeaveAction(BaseModel):
    action: str
    comment: str = ""


class LeaveTypeOut(BaseModel):
    id: int
    name: str
    days_allowed: int

    class Config:
        from_attributes = True


# ---------- Salary ----------
class SalaryOut(BaseModel):
    monthly_wage: float
    yearly_wage: float
    basic_salary: float
    house_rent_allowance: float
    standard_allowance: float
    performance_bonus: float
    leave_travel_allowance: float
    fixed_allowance: float
    pf_employee: float
    pf_employer: float
    professional_tax: float
    net_salary: float = 0.0
    working_days_per_week: int = 6
    break_time_hours: float = 1.0

    class Config:
        from_attributes = True


class SalaryUpdate(BaseModel):
    monthly_wage: float = Field(gt=0)
    working_days_per_week: int = 6
    break_time_hours: float = 1.0


TokenResponse.model_rebuild()
EmployeeCreateResponse.model_rebuild()
