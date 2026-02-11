from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from calendar import monthrange

from app.database import get_db
from app.models import Payslip, User, Attendance, Leave
from app.schemas import PayslipResponse
from app.auth import get_current_user, get_current_admin

router = APIRouter()

def calculate_payslip(user_id: int, month: int, year: int, db: Session):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get total days in month
    total_days = monthrange(year, month)[1]
    
    # Get attendance records for the month
    start_date = date(year, month, 1)
    end_date = date(year, month, total_days)
    
    attendance_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).all()
    
    present_days = len([a for a in attendance_records if a.status == "present"])
    
    # Get approved leaves for the month
    leave_records = db.query(Leave).filter(
        Leave.user_id == user_id,
        Leave.status == "approved",
        Leave.start_date <= end_date,
        Leave.end_date >= start_date
    ).all()
    
    leave_days = sum([l.total_days for l in leave_records])
    absent_days = total_days - present_days - leave_days
    
    # Calculate hours
    regular_hours = sum([a.regular_hours or 0 for a in attendance_records])
    overtime_hours = sum([a.overtime_hours or 0 for a in attendance_records])
    
    # Calculate salary (simple: proportional to present days)
    per_day_salary = user.base_salary / total_days
    gross_salary = per_day_salary * (present_days + leave_days)
    
    # For now, no deductions
    deductions = 0
    net_salary = gross_salary - deductions
    
    return {
        "user_id": user_id,
        "month": month,
        "year": year,
        "base_salary": user.base_salary,
        "total_days": total_days,
        "present_days": present_days,
        "absent_days": absent_days,
        "leave_days": leave_days,
        "regular_hours": regular_hours,
        "overtime_hours": overtime_hours,
        "gross_salary": gross_salary,
        "deductions": deductions,
        "net_salary": net_salary
    }

@router.post("/generate", response_model=PayslipResponse)
def generate_payslip(user_id: int, month: int, year: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    # Check if payslip already exists
    existing = db.query(Payslip).filter(
        Payslip.user_id == user_id,
        Payslip.month == month,
        Payslip.year == year
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Payslip already generated for this period")
    
    payslip_data = calculate_payslip(user_id, month, year, db)
    
    db_payslip = Payslip(**payslip_data)
    db.add(db_payslip)
    db.commit()
    db.refresh(db_payslip)
    return db_payslip

@router.get("/", response_model=List[PayslipResponse])
def get_payslips(user_id: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Payslip)
    
    if user_id:
        query = query.filter(Payslip.user_id == user_id)
    
    return query.order_by(Payslip.year.desc(), Payslip.month.desc()).all()

@router.get("/{payslip_id}", response_model=PayslipResponse)
def get_payslip(payslip_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payslip = db.query(Payslip).filter(Payslip.id == payslip_id).first()
    if not payslip:
        raise HTTPException(status_code=404, detail="Payslip not found")
    return payslip