from database import SessionLocal
from crud import create_user
from schemas import UserCreate
from models import UserRole

def seed():
    db = SessionLocal()
    try:
        print("Creating Admin User...")
        user = create_user(db, UserCreate(username="admin", password="admin123", role=UserRole.ADMIN))
        print(f"Created Admin: {user.username}")
    except Exception as e:
        print(f"Error (maybe user exists): {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
