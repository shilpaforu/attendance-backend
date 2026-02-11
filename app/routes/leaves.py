from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import Leave, User
from app.schemas import LeaveCreate, LeaveResponse
from app.auth import get_current_user, get_current_admin

router = APIRouter()

def calculate_leave_days(start_date, end_date):
    return (end_date - start_date).days + 1

@router.post("/", response_model=LeaveResponse)
def create_leave_request(leave: LeaveCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Calculate total days
    total_days = calculate_leave_days(leave.start_date, leave.end_date)
    
    # Check if user has enough leave balance
    user = db.query(User).filter(User.id == leave.user_id).first()
    if user.leave_balance < total_days:
        raise HTTPException(status_code=400, detail="Insufficient leave balance")
    
    db_leave = Leave(
        user_id=leave.user_id,
        leave_type=leave.leave_type,
        start_date=leave.start_date,
        end_date=leave.end_date,
        total_days=total_days,
        reason=leave.reason,
        status="pending"
    )
    
    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave

@router.get("/", response_model=List[LeaveResponse])
def get_leaves(user_id: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Leave)
    
    if user_id:
        query = query.filter(Leave.user_id == user_id)
    
    return query.all()

@router.put("/{leave_id}/approve", response_model=LeaveResponse)
def approve_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    
    if leave.status != "pending":
        raise HTTPException(status_code=400, detail="Leave already processed")
    
    # Update leave status
    leave.status = "approved"
    leave.approved_by = current_user.id
    leave.approved_at = datetime.utcnow()
    
    # Deduct from user's leave balance
    user = db.query(User).filter(User.id == leave.user_id).first()
    user.leave_balance -= leave.total_days
    
    db.commit()
    db.refresh(leave)
    return leave

@router.put("/{leave_id}/reject", response_model=LeaveResponse)
def reject_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
    
    if leave.status != "pending":
        raise HTTPException(status_code=400, detail="Leave already processed")
    
    leave.status = "rejected"
    leave.approved_by = current_user.id
    leave.approved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(leave)
    return leave