from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Integer
from sqlalchemy.sql import func
from app.db.models.base import Base

class AIAudit(Base):
    __tablename__ = "ai_audits"
    __bind_key__ = "case_store"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String(64), ForeignKey("transactions.transaction_id"), nullable=False)
    timestamp = Column(DateTime, nullable=False, server_default=func.now())
    reason = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)

    def __repr__(self):
        return f"<AIAudit(tx_id='{self.transaction_id}', confidence={self.confidence})>"
