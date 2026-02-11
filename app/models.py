from sqlalchemy import Column, Integer, String, Boolean, DECIMAL, Date, Time, Text, TIMESTAMP, ForeignKey, CheckConstraint
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(20), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone_number = Column(String(20))
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="employee")
    department = Column(String(100))
    designation = Column(String(100))
    base_salary = Column(DECIMAL(10, 2))
    join_date = Column(Date)
    leave_balance = Column(Integer, default=24)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Attendance(Base):
    __tablename__ = "attendance"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    date = Column(Date, nullable=False)
    check_in_time = Column(Time)
    check_out_time = Column(Time)
    total_hours = Column(DECIMAL(5, 2))
    regular_hours = Column(DECIMAL(5, 2))
    overtime_hours = Column(DECIMAL(5, 2))
    status = Column(String(20))
    remarks = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Leave(Base):
    __tablename__ = "leaves"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    leave_type = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False)
    reason = Column(Text)
    status = Column(String(20), default="pending")
    approved_by = Column(Integer, ForeignKey("users.id"))
    approved_at = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Payslip(Base):
    __tablename__ = "payslips"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    base_salary = Column(DECIMAL(10, 2), nullable=False)
    total_days = Column(Integer, nullable=False)
    present_days = Column(Integer, nullable=False)
    absent_days = Column(Integer, nullable=False)
    leave_days = Column(Integer, nullable=False)
    regular_hours = Column(DECIMAL(10, 2))
    overtime_hours = Column(DECIMAL(10, 2))
    gross_salary = Column(DECIMAL(10, 2), nullable=False)
    deductions = Column(DECIMAL(10, 2), default=0)
    net_salary = Column(DECIMAL(10, 2), nullable=False)
    generated_at = Column(TIMESTAMP, server_default=func.now())