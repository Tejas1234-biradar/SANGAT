from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.api.deps import get_case_store_db
from app.schemas.case import (
    IngestRequest,
    IngestResponse,
    PendingCasesResponse,
    PendingCaseItem,
    CaseDetailResponse,
    TransactionDetail,
    ErrorResponse
)
from app.services.ingestion import ingest_payload
from app.db.models.case import Case, CaseTransaction, CaseStatus
from app.db.models.transaction import Transaction


router = APIRouter(prefix="/cases", tags=["Case Store"])


# -------------------------------------------------------
# POST /data/ingest
# Matches API contracts section 4.1
# -------------------------------------------------------

@router.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=201,
    summary="Ingest raw transaction and customer KYC data",
    responses={
        400: {"model": ErrorResponse, "description": "Validation failed"},
        401: {"description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Storage failure"}
    }
)
def ingest_data(
    payload: IngestRequest,
    db: Session = Depends(get_case_store_db)
):
    """
    Ingest raw transaction and customer KYC data.
    Performs validation, normalization, and stores
    immutable transaction snapshots into Case Store.
    Creates a Case linking all transactions to the customer.
    """
    if not payload.transactions:
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": "MISSING_TRANSACTIONS",
                    "message": "At least one transaction is required",
                    "details": {}
                }
            }
        )

    if not payload.customer_profile.customer_id:
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": "MISSING_CUSTOMER_ID",
                    "message": "customer_profile.customer_id is required",
                    "details": {}
                }
            }
        )

    try:
        raw_transactions = [tx.model_dump() for tx in payload.transactions]
        raw_customer = payload.customer_profile.model_dump()

        ingestion_id, case_id = ingest_payload(
            db=db,
            source_system=payload.source_system,
            raw_transactions=raw_transactions,
            raw_customer=raw_customer
        )

        return IngestResponse(ingestion_id=ingestion_id, status="ingested")

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": "STORAGE_FAILURE",
                    "message": "Failed to ingest data into Case Store",
                    "details": {"reason": str(e)}
                }
            }
        )


# -------------------------------------------------------
# GET /cases/pending
# Matches API contracts section 4.2
# -------------------------------------------------------

@router.get(
    "/pending",
    response_model=PendingCasesResponse,
    status_code=200,
    summary="Retrieve cases pending suspicious activity detection",
    responses={
        401: {"description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Server error"}
    }
)
def get_pending_cases(
    limit: Optional[int] = Query(default=50, ge=1, le=500, description="Number of cases to fetch"),
    db: Session = Depends(get_case_store_db)
):
    """
    Retrieve ingested cases that have not yet undergone
    suspicious activity detection.
    Returns cases with status 'ingested' or 'pending_detection'.
    """
    try:
        cases = (
            db.query(Case)
            .filter(Case.status.in_([
                CaseStatus.ingested,
                CaseStatus.pending_detection
            ]))
            .order_by(Case.created_at.asc())
            .limit(limit)
            .all()
        )

        return PendingCasesResponse(
            cases=[
                PendingCaseItem(
                    case_id=str(c.case_id),
                    customer_id=c.customer_id,
                    status=c.status.value
                )
                for c in cases
            ]
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": "SERVER_ERROR",
                    "message": "Failed to fetch pending cases",
                    "details": {"reason": str(e)}
                }
            }
        )


# -------------------------------------------------------
# GET /cases/{case_id}
# Bonus route — fetch full case details with transactions
# -------------------------------------------------------

@router.get(
    "/{case_id}",
    response_model=CaseDetailResponse,
    status_code=200,
    summary="Fetch full case details including all linked transactions",
    responses={
        404: {"model": ErrorResponse, "description": "Case not found"},
        500: {"model": ErrorResponse, "description": "Server error"}
    }
)
def get_case_detail(
    case_id: str,
    db: Session = Depends(get_case_store_db)
):
    """
    Fetch a single case by case_id with all linked transactions.
    Used by downstream services (detection, LLM narrative generator).
    """
    try:
        case = db.query(Case).filter(Case.case_id == case_id).first()

        if not case:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": {
                        "code": "CASE_NOT_FOUND",
                        "message": f"No case found with id: {case_id}",
                        "details": {}
                    }
                }
            )

        # Fetch linked transactions via case_transactions join
        transactions = (
            db.query(Transaction)
            .join(CaseTransaction, CaseTransaction.transaction_id == Transaction.transaction_id)
            .filter(CaseTransaction.case_id == case.case_id)
            .all()
        )

        return CaseDetailResponse(
            case_id=str(case.case_id),
            customer_id=case.customer_id,
            status=case.status.value,
            ingestion_id=case.ingestion_id,
            source_system=case.source_system,
            created_at=case.created_at,
            updated_at=case.updated_at,
            transactions=[
                TransactionDetail(
                    transaction_id=tx.transaction_id,
                    amount=float(tx.amount),
                    currency=tx.currency,
                    type=tx.type,
                    timestamp=tx.timestamp,
                    source_account=tx.source_account,
                    destination_account=tx.destination_account,
                    is_flagged=tx.is_flagged
                )
                for tx in transactions
            ]
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": "SERVER_ERROR",
                    "message": "Failed to fetch case details",
                    "details": {"reason": str(e)}
                }
            }
        )