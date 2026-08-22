from datetime import datetime, date, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Date, Time, Float, ForeignKey,
    Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(10), unique=True, nullable=False)
    logo_url = Column(Text, default="")
    created_at = Column(DateTime, default=utcnow)

    users = relationship("User", back_populates="company")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    login_id = Column(String(20), unique=True, index=True, nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"))
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20), default="")
    role = Column(String(10), nullable=False)
    profile_picture = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    must_change_password = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=True)
    verification_token = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=utcnow)

    company = relationship("Company", back_populates="users")
    profile = relationship("EmployeeProfile", back_populates="user", uselist=False, foreign_keys="EmployeeProfile.user_id")
    attendance_records = relationship("Attendance", back_populates="user")
    leave_requests = relationship("LeaveRequest", back_populates="user", foreign_keys="LeaveRequest.user_id")
    salary = relationship("SalaryStructure", back_populates="user", uselist=False)

    @property
    def company_name(self):
        return self.company.name if self.company else ""

    @property
    def company_logo_url(self):
        return self.company.logo_url if self.company else ""


class EmployeeProfile(Base):
    __tablename__ = "employee_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(10), default="")
    address = Column(Text, default="")
    marital_status = Column(String(20), default="")
    date_of_joining = Column(Date, nullable=False)
    department = Column(String(50), default="")
    designation = Column(String(50), default="")
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    location = Column(String(100), default="")
    bank_name = Column(String(100), default="")
    account_number = Column(String(20), default="")
    ifsc_code = Column(String(15), default="")
    pan_number = Column(String(15), default="")
    documents = Column(Text, default="")

    user = relationship("User", back_populates="profile", foreign_keys=[user_id])


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    date = Column(Date, nullable=False)
    check_in = Column(Time, nullable=True)
    check_out = Column(Time, nullable=True)
    status = Column(String(10), default="absent")
    work_hours = Column(Float, default=0.0)
    extra_hours = Column(Float, default=0.0)

    user = relationship("User", back_populates="attendance_records")

    __table_args__ = (UniqueConstraint("user_id", "date", name="uq_user_date"),)


class LeaveType(Base):
    __tablename__ = "leave_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    days_allowed = Column(Integer, default=24)


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    days = Column(Integer, nullable=False)
    remarks = Column(Text, default="")
    attachment_url = Column(Text, default="")
    status = Column(String(10), default="pending")
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approval_comment = Column(Text, default="")
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="leave_requests", foreign_keys=[user_id])
    leave_type = relationship("LeaveType")


class SalaryStructure(Base):
    __tablename__ = "salary_structures"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
    monthly_wage = Column(Float, nullable=False)
    yearly_wage = Column(Float, nullable=False)
    working_days_per_week = Column(Integer, default=6)
    break_time_hours = Column(Float, default=1.0)
    basic_salary = Column(Float, default=0.0)
    house_rent_allowance = Column(Float, default=0.0)
    standard_allowance = Column(Float, default=0.0)
    performance_bonus = Column(Float, default=0.0)
    leave_travel_allowance = Column(Float, default=0.0)
    fixed_allowance = Column(Float, default=0.0)
    pf_employee = Column(Float, default=0.0)
    pf_employer = Column(Float, default=0.0)
    professional_tax = Column(Float, default=200.0)

    user = relationship("User", back_populates="salary")
