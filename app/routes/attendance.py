from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Attendance, User
from app.schemas import AttendanceCreate, AttendanceResponse
from app.auth import get_current_user

router = APIRouter()

def calculate_hours(check_in, check_out):
    if not check_in or not check_out:
        return None, None, None
    
    # Combine date with time for calculation
    today = datetime.today().date()
    check_in_dt = datetime.combine(today, check_in)
    check_out_dt = datetime.combine(today, check_out)
    
    # Calculate total hours
    total_hours = (check_out_dt - check_in_dt).total_seconds() / 3600
    
    # If more than 9 hours, deduct 1 hour break
    if total_hours > 9:
        total_hours -= 1  # Deduct break
        regular_hours = 9
        overtime_hours = total_hours - 9
    else:
        regular_hours = total_hours
        overtime_hours = 0
    
    return round(total_hours, 2), round(regular_hours, 2), round(overtime_hours, 2)

@router.post("/", response_model=AttendanceResponse)
def create_attendance(attendance: AttendanceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Check if attendance already exists for this date
    existing = db.query(Attendance).filter(
        Attendance.user_id == attendance.user_id,
        Attendance.date == attendance.date
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Attendance already marked for this date")
    
    # Calculate hours if both check-in and check-out provided
    total_hours, regular_hours, overtime_hours = calculate_hours(
        attendance.check_in_time, 
        attendance.check_out_time
    )
    
    # Determine status
    status = "present" if attendance.check_in_time else "absent"
    
    db_attendance = Attendance(
        user_id=attendance.user_id,
        date=attendance.date,
        check_in_time=attendance.check_in_time,
        check_out_time=attendance.check_out_time,
        total_hours=total_hours,
        regular_hours=regular_hours,
        overtime_hours=overtime_hours,
        status=status,
        remarks=attendance.remarks
    )
    
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    return db_attendance

@router.get("/", response_model=List[AttendanceResponse])
def get_attendance(user_id: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Attendance)
    
    if user_id:
        query = query.filter(Attendance.user_id == user_id)
    
    return query.all()

@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(attendance_id: int, check_out_time, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance not found")
    
    attendance.check_out_time = check_out_time
    
    # Recalculate hours
    total_hours, regular_hours, overtime_hours = calculate_hours(
        attendance.check_in_time,
        check_out_time
    )
    
    attendance.total_hours = total_hours
    attendance.regular_hours = regular_hours
    attendance.overtime_hours = overtime_hours
    
    db.commit()
    db.refresh(attendance)
    return attendance