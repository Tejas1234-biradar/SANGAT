from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_internal_db,get_sar_db

router = APIRouter(prefix="/ingestion", tags=["Ingestion"])


@router.post("/pull-batch")
def pull_batch(
    case_db: Session = Depends(get_sar_db),
    internal_db: Session = Depends(get_internal_db),
):

    # Lock + Fetch
    result = case_db.execute("""
        UPDATE transactions
        SET locked = true
        WHERE locked = false
        ORDER BY created_at
        LIMIT 50
        RETURNING *;
    """)

    batch = result.fetchall()

    if not batch:
        return {"message": "No data available"}

    for row in batch:
        internal_db.execute("""
            # INSERT INTO internal_transactions (
            #     external_tid,
            #     uid,
            #     receiver_id,
            #     transaction_amount,
            #     loan_amount,
            #     salary,
            #     account_type
            ) VALUES (
                :external_tid,
                :uid,
                :receiver_id,
                :transaction_amount,
                :loan_amount,
                :salary,
                :account_type
            )
        """, {
            "external_tid": row.tid,
            "uid": row.uid,
            "receiver_id": row.receiver_id,
            "transaction_amount": row.transaction_amount,
            "loan_amount": row.loan_amount,
            "salary": row.salary,
            "account_type": row.account_type,
        })

    internal_db.commit()
    case_db.commit()

    return {
        "message": "Batch pulled successfully",
        "count": len(batch)
    }