from sqlalchemy import Column, String, DateTime, Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.models.base import Base


class RiskCategory(str, enum.Enum):
    Low = "Low"
    Medium = "Medium"
    High = "High"


class CustomerProfile(Base):
    __tablename__ = "customer_profiles"
    __bind_key__ = "case_store"

    customer_id     = Column(String(64), primary_key=True)
    full_name       = Column(String(255), nullable=True)
    occupation      = Column(String(255), nullable=True)
    risk_category   = Column(SAEnum(RiskCategory), nullable=False, default=RiskCategory.Low)
    email           = Column(String(255), nullable=True)
    country         = Column(String(64), nullable=True)
    account_number  = Column(String(64), nullable=True)
    raw_data        = Column(JSONB, nullable=True)
    created_at      = Column(DateTime, nullable=False, server_default=func.now())
    updated_at      = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    transactions    = relationship("Transaction", back_populates="customer")
    cases           = relationship("Case", back_populates="customer")