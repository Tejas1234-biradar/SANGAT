from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.models.base import Base


class CaseStatus(str, enum.Enum):
    ingested                = "ingested"
    pending_detection       = "pending_detection"
    detected_suspicious     = "detected_suspicious"
    detected_not_suspicious = "detected_not_suspicious"
    draft_generated         = "draft_generated"
    under_review            = "under_review"
    approved                = "approved"
    rejected                = "rejected"


class Case(Base):
    __tablename__ = "cases"
    __bind_key__ = "case_store"

    case_id         = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    customer_id     = Column(String(64), ForeignKey("customer_profiles.customer_id"), nullable=False)
    status          = Column(SAEnum(CaseStatus), nullable=False, default=CaseStatus.ingested)
    ingestion_id    = Column(String(64), unique=True, nullable=False)
    source_system   = Column(String(128), nullable=False)
    created_at      = Column(DateTime, nullable=False, server_default=func.now())
    updated_at      = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer            = relationship("CustomerProfile", back_populates="cases")
    case_transactions   = relationship("CaseTransaction", back_populates="case", cascade="all, delete-orphan")


class CaseTransaction(Base):
    __tablename__ = "case_transactions"
    __bind_key__ = "case_store"

    case_id         = Column(UUID(as_uuid=True), ForeignKey("cases.case_id", ondelete="CASCADE"), primary_key=True)
    transaction_id  = Column(String(64), ForeignKey("transactions.transaction_id", ondelete="CASCADE"), primary_key=True)

    # Relationships
    case            = relationship("Case", back_populates="case_transactions")
    transaction     = relationship("Transaction", back_populates="case_transactions")