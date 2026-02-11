from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, time, datetime
from decimal import Decimal

# User Schemas
class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    base_salary: Optional[Decimal] = None
    join_date: Optional[date] = None

class UserCreate(UserBase):
    password: str
    role: Optional[str] = "employee"

class UserResponse(UserBase):
    id: int
    employee_id: str
    role: str
    leave_balance: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Attendance Schemas
class AttendanceBase(BaseModel):
    date: date
    check_in_time: Optional[time] = None
    check_out_time: Optional[time] = None
    remarks: Optional[str] = None

class AttendanceCreate(AttendanceBase):
    user_id: int

class AttendanceResponse(AttendanceBase):
    id: int
    user_id: int
    total_hours: Optional[Decimal] = None
    regular_hours: Optional[Decimal] = None
    overtime_hours: Optional[Decimal] = None
    status: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Leave Schemas
class LeaveBase(BaseModel):
    leave_type: str
    start_date: date
    end_date: date
    reason: Optional[str] = None

class LeaveCreate(LeaveBase):
    user_id: int

class LeaveResponse(LeaveBase):
    id: int
    user_id: int
    total_days: int
    status: str
    approved_by: Optional[int] = None
    approved_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Payslip Schemas
class PayslipResponse(BaseModel):
    id: int
    user_id: int
    month: int
    year: int
    base_salary: Decimal
    total_days: int
    present_days: int
    absent_days: int
    leave_days: int
    regular_hours: Optional[Decimal] = None
    overtime_hours: Optional[Decimal] = None
    gross_salary: Decimal
    deductions: Decimal
    net_salary: Decimal
    generated_at: datetime
    
    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str