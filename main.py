from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud, auth
from database import engine, get_db

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Farmer Management System")

# CORS
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://*.vercel.app",  # Vercel deployments
    "https://*.onrender.com",  # Render deployments
    "*"  # Allow all for demo - remove in production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Root Endpoint ---
@app.get("/")
def read_root():
    return {
        "message": "Farmer Management System API",
        "status": "running",
        "docs": "/docs",
        "version": "1.0.0"
    }

# --- Auth ---
@app.post("/auth/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)

@app.post("/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user(db, username=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role, "username": user.username}

@app.get("/auth/me", response_model=schemas.UserResponse)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# --- Dashboard ---
@app.get("/dashboard", response_model=schemas.DashboardStats)
def get_dashboard_data(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.get_dashboard_stats(db)

# --- Farmers ---
@app.post("/farmers", response_model=schemas.FarmerResponse)
def create_farmer(farmer: schemas.FarmerCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.create_farmer(db=db, farmer=farmer, user_id=current_user.id)

@app.get("/farmers", response_model=List[schemas.FarmerResponse])
def read_farmers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Admin sees all, User sees only theirs? 
    # Spec says "User Login – Each user can manage their own farmers". 
    # Admin has full access.
    if current_user.role == models.UserRole.ADMIN:
        return crud.get_farmers(db, skip=skip, limit=limit)
    else:
        return crud.get_farmers(db, user_id=current_user.id, skip=skip, limit=limit)

@app.get("/farmers/{farmer_id}", response_model=schemas.FarmerResponse)
def read_farmer(farmer_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    db_farmer = crud.get_farmer(db, farmer_id=farmer_id)
    if not db_farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")
    if current_user.role != models.UserRole.ADMIN and db_farmer.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this farmer")
    return db_farmer

# --- Stock ---
@app.post("/stock", response_model=schemas.StockResponse)
def create_stock(stock: schemas.StockCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Assuming any user can add stock for now, or restrict to Admin? 
    # Spec says "Admin has full access... User Login – Each user can manage their own farmers".
    # Stock seems global or at least shared? Let's allow all for now but usually stock is central.
    # Let's restrict to Admin for better management as per "Pesticide & Fertilizer Stock Management"
    # But usually users might sell from their stock?
    # Spec says "Pesticide & Fertilizer Stock Management" is a main feature. 
    # Let's allow both for now.
    return crud.create_stock(db=db, stock=stock)

@app.get("/stock", response_model=List[schemas.StockResponse])
def read_stock(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.get_stock(db, skip=skip, limit=limit)

# --- Sales ---
@app.post("/sales", response_model=schemas.SaleResponse)
def create_sale(sale: schemas.SaleCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify authorization for farmer
    db_farmer = crud.get_farmer(db, farmer_id=sale.farmer_id)
    if not db_farmer:
         raise HTTPException(status_code=404, detail="Farmer not found")
    # if current_user.role != models.UserRole.ADMIN and db_farmer.user_id != current_user.id:
    #     raise HTTPException(status_code=403, detail="Not authorized")
    
    try:
        return crud.create_sale(db=db, sale=sale)
    except ValueError as e:
        error_message = str(e)
        if "not found" in error_message:
            raise HTTPException(status_code=404, detail=error_message)
        elif "Insufficient stock" in error_message:
            raise HTTPException(status_code=400, detail=error_message)
        else:
            raise HTTPException(status_code=400, detail=error_message)

@app.get("/sales/farmer/{farmer_id}", response_model=List[schemas.SaleResponse])
def read_sales(farmer_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.get_sales_by_farmer(db, farmer_id=farmer_id)

# --- Advances ---
@app.post("/advances", response_model=schemas.AdvanceResponse)
def create_advance(advance: schemas.AdvanceCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.create_advance(db=db, advance=advance)

@app.get("/advances/farmer/{farmer_id}", response_model=List[schemas.AdvanceResponse])
def read_advances(farmer_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.get_advances_by_farmer(db, farmer_id=farmer_id)

# --- Samples ---
@app.post("/samples", response_model=schemas.SampleResponse)
def create_sample(sample: schemas.SampleCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    result = crud.create_sample(db=db, sample=sample)
    if result is None:
        raise HTTPException(
            status_code=400, 
            detail="Cannot add sample: Farmer already has an approved sample"
        )
    return result

@app.put("/samples/{sample_id}", response_model=schemas.SampleResponse)
def update_sample(sample_id: int, update: schemas.SampleUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.update_sample_status(db=db, sample_id=sample_id, update_data=update)

@app.get("/samples/farmer/{farmer_id}", response_model=List[schemas.SampleResponse])
def read_samples(farmer_id: int, db: Session = Depends(get_db)):
    return db.query(models.Sample).filter(models.Sample.farmer_id == farmer_id).all()

# --- Payment Settlement ---
@app.post("/payments/calculate", response_model=schemas.PaymentCalculationRequest)
def calculate_payment(data: schemas.PaymentCalculationRequest):
    # This endpoint just validates/echoes back or performs specific calc if needed before saving.
    # The client might do the calculation or we do it here.
    # Spec: "System auto-calculates: Total Amount = Quantity × Rate"
    # "Minus Advance... Minus Fertilizer... Shows Gross, Deductions, Net"
    # To do this fully on server we need to fetch all sales/advances.
    # Let's make a richer endpoint:
    pass 

@app.post("/payments/preview_settlement")
def preview_settlement(farmer_id: int, total_cultivation_qty: float, rate_per_kg: float, db: Session = Depends(get_db)):
    # Get the approved sample for this farmer
    approved_sample = crud.get_approved_sample_by_farmer(db, farmer_id)
    
    if not approved_sample:
        raise HTTPException(
            status_code=400,
            detail="Cannot create settlement: Farmer has no approved sample"
        )
    
    # Use approved_qty from the approved sample
    approved_qty = approved_sample.approved_qty
    
    # 1. Total Amount
    gross_amount = approved_qty * rate_per_kg
    
    # 2. Get Deductions
    sales = crud.get_sales_by_farmer(db, farmer_id)
    advances = crud.get_advances_by_farmer(db, farmer_id)
    
    total_sales = sum(s.total_amount for s in sales)
    total_advances = sum(a.amount for a in advances)
    
    total_deductions = total_sales + total_advances
    net_payable = gross_amount - total_deductions
    
    return {
        "farmer_id": farmer_id,
        "total_cultivation_qty": total_cultivation_qty,
        "approved_qty": approved_qty,  # Auto-fetched from approved sample
        "rate_per_kg": rate_per_kg,
        "gross_amount": gross_amount,
        "total_sales_deduction": total_sales,
        "total_advances_deduction": total_advances,
        "total_deductions": total_deductions,
        "net_payable_amount": net_payable
    }

@app.post("/payments/settle", response_model=schemas.PaymentResponse)
def settle_payment(payment: schemas.PaymentSettlementCreate, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return crud.create_payment_settlement(db=db, payment=payment)
