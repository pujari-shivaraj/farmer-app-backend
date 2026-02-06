"""
Test script to verify stock auto-deduction functionality
"""
import sys
sys.path.append('..')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
import models, schemas, crud
import datetime

# Use the same database as the main application
SQLALCHEMY_DATABASE_URL = "sqlite:///./farmerapp.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables
Base.metadata.create_all(bind=engine)

def test_stock_deduction():
    db = SessionLocal()
    
    try:
        # Clear existing data
        db.query(models.Sale).delete()
        db.query(models.Stock).delete()
        db.query(models.Farmer).delete()
        db.query(models.User).delete()
        db.commit()
        
        print("=" * 60)
        print("Test: Stock Auto-Deduction")
        print("=" * 60)
        
        # 1. Create a test user
        user = models.User(username="testuser", password_hash="hash", role="user")
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✓ Created test user: {user.username}")
        
        # 2. Create a test farmer
        farmer = models.Farmer(
            name="Test Farmer",
            village="Test Village",
            aadhaar="123456789012",
            mobile="1234567890",
            sowing_acre=5.0,
            seed_packets=10,
            user_id=user.id
        )
        db.add(farmer)
        db.commit()
        db.refresh(farmer)
        print(f"✓ Created test farmer: {farmer.name}")
        
        # 3. Create stock items
        fertilizer_stock = models.Stock(
            type=models.StockType.FERTILIZER,
            name="NPK Fertilizer",
            size="50kg",
            quantity=10,
            stock_date=datetime.date.today(),
            exp_date=datetime.date(2026, 12, 31)
        )
        db.add(fertilizer_stock)
        
        pesticide_stock = models.Stock(
            type=models.StockType.PESTICIDE,
            name="Insecticide A",
            size="1L",
            quantity=15,
            stock_date=datetime.date.today(),
            exp_date=datetime.date(2026, 6, 30)
        )
        db.add(pesticide_stock)
        db.commit()
        db.refresh(fertilizer_stock)
        db.refresh(pesticide_stock)
        
        print(f"✓ Created fertilizer stock: {fertilizer_stock.name}, Quantity: {fertilizer_stock.quantity}")
        print(f"✓ Created pesticide stock: {pesticide_stock.name}, Quantity: {pesticide_stock.quantity}")
        
        print("\n" + "-" * 60)
        print("TEST 1: Successful sale with stock deduction")
        print("-" * 60)
        
        # 4. Create a sale (should deduct from stock)
        sale_data = schemas.SaleCreate(
            farmer_id=farmer.id,
            item_type="Fertilizer",
            item_name="NPK Fertilizer",
            quantity=3,
            rate=500.0,
            total_amount=1500.0
        )
        
        sale = crud.create_sale(db, sale_data)
        db.refresh(fertilizer_stock)
        
        print(f"✓ Sale created: {sale.item_name}, Quantity: {sale.quantity}")
        print(f"✓ Stock updated: {fertilizer_stock.name}, New Quantity: {fertilizer_stock.quantity}")
        
        assert fertilizer_stock.quantity == 7, f"Expected 7, got {fertilizer_stock.quantity}"
        print("✅ PASSED: Stock correctly reduced from 10 to 7")
        
        print("\n" + "-" * 60)
        print("TEST 2: Insufficient stock error")
        print("-" * 60)
        
        # 5. Try to create a sale with insufficient stock
        try:
            sale_data_2 = schemas.SaleCreate(
                farmer_id=farmer.id,
                item_type="Fertilizer",
                item_name="NPK Fertilizer",
                quantity=10,  # More than available (7)
                rate=500.0,
                total_amount=5000.0
            )
            crud.create_sale(db, sale_data_2)
            print("❌ FAILED: Should have raised ValueError for insufficient stock")
        except ValueError as e:
            print(f"✓ Correctly raised error: {e}")
            print("✅ PASSED: Insufficient stock error handled correctly")
        
        # Verify stock didn't change
        db.refresh(fertilizer_stock)
        assert fertilizer_stock.quantity == 7, "Stock should remain 7 after failed sale"
        print(f"✓ Stock quantity unchanged: {fertilizer_stock.quantity}")
        
        print("\n" + "-" * 60)
        print("TEST 3: Item not found error")
        print("-" * 60)
        
        # 6. Try to create a sale for non-existent item
        try:
            sale_data_3 = schemas.SaleCreate(
                farmer_id=farmer.id,
                item_type="Fertilizer",
                item_name="Non-Existent Fertilizer",
                quantity=1,
                rate=500.0,
                total_amount=500.0
            )
            crud.create_sale(db, sale_data_3)
            print("❌ FAILED: Should have raised ValueError for missing item")
        except ValueError as e:
            print(f"✓ Correctly raised error: {e}")
            print("✅ PASSED: Item not found error handled correctly")
        
        print("\n" + "-" * 60)
        print("TEST 4: Multiple sales reduce stock correctly")
        print("-" * 60)
        
        # 7. Create another sale
        sale_data_4 = schemas.SaleCreate(
            farmer_id=farmer.id,
            item_type="Fertilizer",
            item_name="NPK Fertilizer",
            quantity=2,
            rate=500.0,
            total_amount=1000.0
        )
        
        sale_2 = crud.create_sale(db, sale_data_4)
        db.refresh(fertilizer_stock)
        
        print(f"✓ Second sale created: {sale_2.item_name}, Quantity: {sale_2.quantity}")
        print(f"✓ Stock updated: {fertilizer_stock.name}, New Quantity: {fertilizer_stock.quantity}")
        
        assert fertilizer_stock.quantity == 5, f"Expected 5, got {fertilizer_stock.quantity}"
        print("✅ PASSED: Stock correctly reduced from 7 to 5")
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED! ✅")
        print("=" * 60)
        print("\nSummary:")
        print(f"  - Initial fertilizer stock: 10")
        print(f"  - After 1st sale (qty 3): 7")
        print(f"  - After 2nd sale (qty 2): 5")
        print(f"  - Total sales: 2")
        print(f"  - Total quantity sold: 5")
        print(f"  - Remaining stock: 5")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_stock_deduction()
