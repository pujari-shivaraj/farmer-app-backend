"""
Database initialization script for production deployment.
This script creates tables and seeds the initial admin user.
Run this once after deploying to production.
"""
from database import SessionLocal, engine
from crud import create_user, get_user
from schemas import UserCreate
from models import UserRole, Base

def init_database():
    """Initialize database tables and create admin user if not exists."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")
    
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing_admin = get_user(db, username="admin")
        if existing_admin:
            print("✓ Admin user already exists")
            return
        
        # Create admin user
        print("Creating admin user...")
        admin_user = create_user(
            db, 
            UserCreate(
                username="admin", 
                password="admin123", 
                role=UserRole.ADMIN
            )
        )
        print(f"✓ Admin user created: {admin_user.username}")
        print("  Username: admin")
        print("  Password: admin123")
        print("  ⚠️  IMPORTANT: Change the default password after first login!")
        
    except Exception as e:
        print(f"✗ Error during initialization: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
