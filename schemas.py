from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from models import UserRole, StockType, SampleStatus, PaymentStatus

# --- Auth ---
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.USER

class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    class Config:
        orm_mode = True

# --- Farmer ---
class FarmerBase(BaseModel):
    name: str
    village: str
    aadhaar: str
    mobile: str
    sowing_acre: float
    seed_packets: int
    account_number: Optional[str] = None
    ifsc_code: Optional[str] = None
    bank_name: Optional[str] = None

class FarmerCreate(FarmerBase):
    pass

class FarmerResponse(FarmerBase):
    id: int
    user_id: int
    class Config:
        orm_mode = True

# --- Stock ---
class StockBase(BaseModel):
    type: StockType
    name: str
    size: str
    mfg_date: Optional[date] = None
    exp_date: Optional[date] = None
    buyer_name: Optional[str] = None
    quantity: int

class StockCreate(StockBase):
    pass

class StockUpdate(BaseModel):
    quantity: int

class StockResponse(StockBase):
    id: int
    stock_date: date
    class Config:
        orm_mode = True

# --- Sales ---
class SaleBase(BaseModel):
    farmer_id: int
    item_type: str
    item_name: str
    quantity: float
    rate: float
    total_amount: float

class SaleCreate(SaleBase):
    pass

class SaleResponse(SaleBase):
    id: int
    date: date
    class Config:
        orm_mode = True

# --- Advances ---
class AdvanceBase(BaseModel):
    farmer_id: int
    amount: float
    notes: Optional[str] = None

class AdvanceCreate(AdvanceBase):
    pass

class AdvanceResponse(AdvanceBase):
    id: int
    date: date
    class Config:
        orm_mode = True

# --- Samples ---
class SampleBase(BaseModel):
    farmer_id: int
    crop_type: str
    sample_qty: float

class SampleCreate(SampleBase):
    pass

class SampleUpdate(BaseModel):
    status: SampleStatus
    grade: Optional[str] = None
    approved_qty: Optional[float] = 0.0

class SampleResponse(SampleBase):
    id: int
    sample_date: date
    status: str
    grade: Optional[str]
    approved_qty: float
    class Config:
        orm_mode = True

# --- Payments ---
class PaymentCalculationRequest(BaseModel):
    farmer_id: int
    total_cultivation_qty: float
    approved_qty: float
    rate_per_kg: float

class PaymentSettlementCreate(PaymentCalculationRequest):
    gross_amount: float
    total_sales_deduction: float
    total_advances_deduction: float
    other_deductions: float = 0.0
    net_payable_amount: float
    payment_mode: str
    status: PaymentStatus = PaymentStatus.PAID

class PaymentResponse(PaymentSettlementCreate):
    id: int
    transaction_date: date
    class Config:
        orm_mode = True

# --- Aggregated Reports ---
class DashboardStats(BaseModel):
    total_farmers: int
    total_sales_amount: float
    total_advances_given: float
    stock_summary: dict
