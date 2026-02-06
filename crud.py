from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas, auth

# --- User ---
def get_user(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, password_hash=hashed_password, role=user.role)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Farmer ---
def get_farmers(db: Session, user_id: int = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Farmer)
    if user_id:
        query = query.filter(models.Farmer.user_id == user_id)
    return query.offset(skip).limit(limit).all()

def create_farmer(db: Session, farmer: schemas.FarmerCreate, user_id: int):
    # Check if Aadhar already exists
    existing_farmer = db.query(models.Farmer).filter(models.Farmer.aadhaar == farmer.aadhaar).first()
    if existing_farmer:
        return None
        
    db_farmer = models.Farmer(**farmer.dict(), user_id=user_id)
    db.add(db_farmer)
    db.commit()
    db.refresh(db_farmer)
    return db_farmer

def get_farmer(db: Session, farmer_id: int):
    return db.query(models.Farmer).filter(models.Farmer.id == farmer_id).first()

# --- Stock ---
def get_stock(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Stock).offset(skip).limit(limit).all()

def create_stock(db: Session, stock: schemas.StockCreate):
    db_stock = models.Stock(**stock.dict())
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock

def update_stock_quantity(db: Session, stock_id: int, quantity: int):
    db_stock = db.query(models.Stock).filter(models.Stock.id == stock_id).first()
    if db_stock:
        db_stock.quantity = quantity
        db.commit()
        db.refresh(db_stock)
    return db_stock

def get_stock_by_type_and_name(db: Session, item_type: str, item_name: str):
    """Get stock items matching the given type and name, ordered by expiry date (FIFO)"""
    return db.query(models.Stock).filter(
        models.Stock.type == item_type,
        models.Stock.name == item_name,
        models.Stock.quantity > 0
    ).order_by(models.Stock.exp_date.asc()).all()

# --- Sales ---
def create_sale(db: Session, sale: schemas.SaleCreate):
    # Find matching stock items (FIFO - earliest expiry first)
    stock_items = get_stock_by_type_and_name(db, sale.item_type, sale.item_name)
    
    if not stock_items:
        raise ValueError(f"Stock item not found: {sale.item_type} - {sale.item_name}")
    
    # Calculate total available stock
    total_available = sum(item.quantity for item in stock_items)
    
    if total_available < sale.quantity:
        raise ValueError(f"Insufficient stock. Available: {total_available}, Requested: {sale.quantity}")
    
    # Deduct stock quantity (FIFO)
    remaining_to_deduct = sale.quantity
    for stock_item in stock_items:
        if remaining_to_deduct <= 0:
            break
        
        if stock_item.quantity >= remaining_to_deduct:
            # This stock item has enough quantity
            stock_item.quantity -= remaining_to_deduct
            remaining_to_deduct = 0
        else:
            # Use all of this stock item and continue to next
            remaining_to_deduct -= stock_item.quantity
            stock_item.quantity = 0
    
    # Create the sale record
    db_sale = models.Sale(**sale.dict())
    db.add(db_sale)
    db.commit()
    db.refresh(db_sale)
    return db_sale

def get_sales_by_farmer(db: Session, farmer_id: int):
    return db.query(models.Sale).filter(models.Sale.farmer_id == farmer_id).all()

# --- Advances ---
def create_advance(db: Session, advance: schemas.AdvanceCreate):
    db_advance = models.Advance(**advance.dict())
    db.add(db_advance)
    db.commit()
    db.refresh(db_advance)
    return db_advance

def get_advances_by_farmer(db: Session, farmer_id: int):
    return db.query(models.Advance).filter(models.Advance.farmer_id == farmer_id).all()

# --- Samples ---
def create_sample(db: Session, sample: schemas.SampleCreate):
    # Check if farmer already has an approved sample
    existing_approved_sample = db.query(models.Sample).filter(
        models.Sample.farmer_id == sample.farmer_id,
        models.Sample.status == models.SampleStatus.APPROVED
    ).first()
    
    if existing_approved_sample:
        # Return None to indicate sample cannot be created
        return None
    
    db_sample = models.Sample(**sample.dict())
    db.add(db_sample)
    db.commit()
    db.refresh(db_sample)
    return db_sample

def update_sample_status(db: Session, sample_id: int, update_data: schemas.SampleUpdate):
    db_sample = db.query(models.Sample).filter(models.Sample.id == sample_id).first()
    if db_sample:
        db_sample.status = update_data.status
        if update_data.grade:
            db_sample.grade = update_data.grade
        if update_data.approved_qty:
            db_sample.approved_qty = update_data.approved_qty
        db.commit()
        db.refresh(db_sample)
    return db_sample

def get_approved_sample_by_farmer(db: Session, farmer_id: int):
    """Get the approved sample for a farmer, if it exists."""
    return db.query(models.Sample).filter(
        models.Sample.farmer_id == farmer_id,
        models.Sample.status == models.SampleStatus.APPROVED
    ).first()

# --- Payments ---
def create_payment_settlement(db: Session, payment: schemas.PaymentSettlementCreate):
    db_payment = models.PaymentSettlement(**payment.dict())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

# --- Dashboard ---
def get_dashboard_stats(db: Session):
    total_farmers = db.query(models.Farmer).count()
    total_sales = db.query(func.sum(models.Sale.total_amount)).scalar() or 0.0
    total_advances = db.query(func.sum(models.Advance.amount)).scalar() or 0.0
    
    # Simple stock summary
    pesticide_stock = db.query(func.sum(models.Stock.quantity)).filter(models.Stock.type == models.StockType.PESTICIDE).scalar() or 0
    fertilizer_stock = db.query(func.sum(models.Stock.quantity)).filter(models.Stock.type == models.StockType.FERTILIZER).scalar() or 0
    
    return {
        "total_farmers": total_farmers,
        "total_sales_amount": total_sales,
        "total_advances_given": total_advances,
        "stock_summary": {
            "Pesticide": pesticide_stock,
            "Fertilizer": fertilizer_stock
        }
    }
