import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app.services.ingestion import ingest_payload
from app.db.session import CaseStoreSession, case_store_engine
from app.db.models.base import Base
from app.db.models.ai_audit import AIAudit
from app.db.models.transaction import Transaction

def test_integration():
    # Ensure tables exist
    print("--- Syncing Database Schema ---")
    Base.metadata.create_all(bind=case_store_engine)
    
    db = CaseStoreSession()
    try:
        # 1. Prepare a suspicious payload
        # Rule: High Value Transaction, No Income (50 points)
        # Threshold is >= 50.
        raw_customer = {
            "customer_id": "test_user_001",
            "full_name": "Test User",
            "AnnualIncome": 0,
            "AccountOpeningDate": "2020-01-01"
        }
        
        raw_transactions = [
            {
                "transaction_id": "tx_flagged_001",
                "amount": 20000.0,
                "currency": "USD",
                "type": "TRANSFER",
                "timestamp": "2024-03-28T10:00:00",
                "source_account": "test_user_001",
                "destination_account": "receiver_001"
            }
        ]
        
        print("--- Starting Ingestion ---")
        ingestion_id, case_id = ingest_payload(db, "TEST_SYSTEM", raw_transactions, raw_customer)
        print(f"Ingested Case: {case_id}")
        
        # 2. Verify Audit entry
        audit = db.query(AIAudit).filter(AIAudit.transaction_id == "tx_flagged_001").first()
        
        if audit:
            print("\n✅ SUCCESS: AI Audit record found!")
            print(f"Transaction ID: {audit.transaction_id}")
            print(f"Confidence: {audit.confidence}")
            print(f"AI Explanation: {audit.reason}")
        else:
            print("\n❌ FAILURE: No AI Audit record created for flagged transaction.")
            
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_integration()
