from db.database_connection import session_local
from models.user import User, UserRole
from utils.password import hash_password

db = session_local()

try:
    existing_admin = db.query(User).filter(
        User.role == UserRole.ADMIN
    ).first()

    if existing_admin:
        print("Admin already exists.")
    else:
        admin = User(
            name="Admin",
            email="admin@gmail.com",
            password=hash_password("Admin@123"),
            status=True,
            role=UserRole.ADMIN
        )

        db.add(admin)
        db.commit()

        print("Admin created successfully.")

finally:
    db.close()