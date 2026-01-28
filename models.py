from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Enum as SqEnum
from sqlalchemy.orm import relationship
from database import Base
import enum
import datetime

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String, default=UserRole.USER)
    
    farmers = relationship("Farmer", back_populates="managed_by_user")

class Farmer(Base):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    village = Column(String)
    aadhaar = Column(String, unique=True, index=True)
    mobile = Column(String)
    sowing_acre = Column(Float)
    seed_packets = Column(Integer)
    # Bank Details
    account_number = Column(String, nullable=True)
    ifsc_code = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    
    user_id = Column(Integer, ForeignKey("users.id"))
    managed_by_user = relationship("User", back_populates="farmers")
    
    sales = relationship("Sale", back_populates="farmer")
    advances = relationship("Advance", back_populates="farmer")
    samples = relationship("Sample", back_populates="farmer")
    payments = relationship("PaymentSettlement", back_populates="farmer")

class StockType(str, enum.Enum):
    PESTICIDE = "Pesticide"
    FERTILIZER = "Fertilizer"

class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String) # StockType
    name = Column(String)
    size = Column(String)
    stock_date = Column(Date, default=datetime.date.today)
    mfg_date = Column(Date, nullable=True)
    exp_date = Column(Date, nullable=True)
    buyer_name = Column(String, nullable=True) # Source from where it was bought
    quantity = Column(Integer)

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    item_type = Column(String) # Pesticide or Fertilizer
    item_name = Column(String)
    quantity = Column(Float)
    rate = Column(Float)
    total_amount = Column(Float)
    date = Column(Date, default=datetime.date.today)

    farmer = relationship("Farmer", back_populates="sales")

class Advance(Base):
    __tablename__ = "advances"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    amount = Column(Float)
    date = Column(Date, default=datetime.date.today)
    notes = Column(String, nullable=True)

    farmer = relationship("Farmer", back_populates="advances")

class SampleStatus(str, enum.Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"

class Sample(Base):
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    crop_type = Column(String)
    sample_date = Column(Date, default=datetime.date.today)
    sample_qty = Column(Float)
    status = Column(String, default=SampleStatus.PENDING)
    grade = Column(String, nullable=True) # A, B, C
    approved_qty = Column(Float, default=0.0)

    farmer = relationship("Farmer", back_populates="samples")

class PaymentStatus(str, enum.Enum):
    PAID = "Paid"
    PENDING = "Pending"

class PaymentSettlement(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    transaction_date = Column(Date, default=datetime.date.today)
    
    total_cultivation_qty = Column(Float) # Total received
    approved_qty = Column(Float)
    rate_per_kg = Column(Float)
    
    gross_amount = Column(Float) # approved_qty * rate
    
    # Deductions
    total_sales_deduction = Column(Float)
    total_advances_deduction = Column(Float)
    other_deductions = Column(Float, default=0.0)
    
    net_payable_amount = Column(Float)
    
    payment_mode = Column(String, nullable=True) # Cash/Bank/UPI
    status = Column(String, default=PaymentStatus.PENDING)

    farmer = relationship("Farmer", back_populates="payments")
