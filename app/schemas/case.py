from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


# -------------------------------------------------------
# Shared sub-models (API contracts section 3)
# -------------------------------------------------------

class TransactionPayload(BaseModel):
    """Matches API contracts section 3.1"""
    transaction_id: str
    amount: float
    currency: str = "USD"
    type: str
    timestamp: str                          # ISO8601 string from caller
    source_account: Optional[str] = None
    destination_account: Optional[str] = None
    customer_id: Optional[str] = None
    is_flagged: Optional[bool] = False


class CustomerProfilePayload(BaseModel):
    """Matches API contracts section 3.2"""
    customer_id: str
    occupation: Optional[str] = None
    risk_category: Optional[str] = "Low"
    full_name: Optional[str] = None
    email: Optional[str] = None
    country: Optional[str] = None
    account_number: Optional[str] = None


# -------------------------------------------------------
# POST /data/ingest — request & response
# -------------------------------------------------------

class IngestRequest(BaseModel):
    """Matches API contracts section 4.1 request"""
    source_system: str
    transactions: List[TransactionPayload]
    customer_profile: CustomerProfilePayload


class IngestResponse(BaseModel):
    """Matches API contracts section 4.1 response"""
    ingestion_id: str
    status: str = "ingested"


# -------------------------------------------------------
# GET /cases/pending — response
# -------------------------------------------------------

class PendingCaseItem(BaseModel):
    """Single case in pending list"""
    case_id: str
    customer_id: str
    status: str


class PendingCasesResponse(BaseModel):
    """Matches API contracts section 4.2 response"""
    cases: List[PendingCaseItem]


# -------------------------------------------------------
# GET /cases/{case_id} — response (bonus detail route)
# -------------------------------------------------------

class TransactionDetail(BaseModel):
    transaction_id: str
    amount: float
    currency: str
    type: str
    timestamp: datetime
    source_account: Optional[str]
    destination_account: Optional[str]
    is_flagged: bool

    class Config:
        from_attributes = True


class CaseDetailResponse(BaseModel):
    case_id: str
    customer_id: str
    status: str
    ingestion_id: str
    source_system: str
    created_at: datetime
    updated_at: datetime
    transactions: List[TransactionDetail]

    class Config:
        from_attributes = True


# -------------------------------------------------------
# Shared error format (API contracts error schema)
# -------------------------------------------------------

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = {}


class ErrorResponse(BaseModel):
    error: ErrorDetail