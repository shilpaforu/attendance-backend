from app.database import SessionLocal
from app.models import User
from app.auth import hash_password
from datetime import date

db = SessionLocal()

admin = User(
    employee_id="EMP001",
    first_name="Admin",
    last_name="User",
    email="admin@test.com",
    phone_number="1234567890",
    password=hash_password("admin123"),
    role="admin",
    department="IT",
    designation="System Admin",
    base_salary=100000,
    join_date=date.today(),
    is_active=True
)

db.add(admin)
db.commit()
print("Admin user created! Email: admin@test.com, Password: admin123")
db.close()