from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse
from app.auth import hash_password, get_current_user, get_current_admin

router = APIRouter()

def generate_employee_id(db: Session) -> str:
    last_user = db.query(User).order_by(User.id.desc()).first()
    if last_user and last_user.employee_id:
        last_num = int(last_user.employee_id.replace("EMP", ""))
        new_num = last_num + 1
    else:
        new_num = 1
    return f"EMP{new_num:03d}"

@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    employee_id = generate_employee_id(db)
    hashed_password = hash_password(user.password)
    
    db_user = User(
        employee_id=employee_id,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        phone_number=user.phone_number,
        password=hashed_password,
        role=user.role,
        department=user.department,
        designation=user.designation,
        base_salary=user.base_salary,
        join_date=user.join_date
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    users = db.query(User).all()
    return users

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user