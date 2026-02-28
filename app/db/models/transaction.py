from sqlalchemy import Column, String, Numeric, Boolean, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.models.base import Base


class Transaction(Base):
    __tablename__ = "transactions"
    __bind_key__ = "case_store"

    transaction_id      = Column(String(64), primary_key=True)
    customer_id         = Column(String(64), ForeignKey("customer_profiles.customer_id"), nullable=False)
    amount              = Column(Numeric(18, 2), nullable=False)
    currency            = Column(String(8), nullable=False, default="USD")
    type                = Column(String(64), nullable=False)
    timestamp           = Column(DateTime, nullable=False)
    source_account      = Column(String(64), nullable=True)
    destination_account = Column(String(64), nullable=True)
    is_flagged          = Column(Boolean, default=False)
    raw_data            = Column(JSONB, nullable=True)
    created_at          = Column(DateTime, nullable=False, server_default=func.now())

    # Relationships
    customer            = relationship("CustomerProfile", back_populates="transactions")
    case_transactions   = relationship("CaseTransaction", back_populates="transaction")