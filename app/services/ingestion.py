import uuid
import hashlib
import random
from datetime import datetime
from typing import List, Dict, Any, Tuple

from sqlalchemy.orm import Session

from app.db.models.customer import CustomerProfile, RiskCategory
from app.db.models.transaction import Transaction
from app.db.models.case import Case, CaseTransaction, CaseStatus
from app.db.models.ai_audit import AIAudit
from app.services.FraudDetection.fraud_detection_engine import FraudDetectionEngine
from app.services.llm.explanation_service import explanation_service


# -------------------------------------------------------
# Constants
# -------------------------------------------------------

OCCUPATIONS = [
    "Software Engineer", "Accountant", "Teacher", "Doctor",
    "Lawyer", "Retail Worker", "Business Owner", "Nurse",
    "Financial Analyst", "Consultant", "Architect", "Driver",
    "Marketing Manager", "Student", "Retired"
]

COUNTRIES = [
    "US", "GB", "DE", "FR", "IN", "SG", "AE", "CA", "AU", "NG"
]

TRANSACTION_TYPE_MAP = {
    "CASH": "cash_deposit",
    "TRANSFER": "wire_transfer",
    "PAYMENT": "payment",
    "DEBIT": "debit",
    "CREDIT": "credit",
    "CHEQUE": "cheque",
}


# -------------------------------------------------------
# Customer Normalization & Synthetic Generation
# -------------------------------------------------------

def generate_synthetic_customer(account_number: str) -> Dict[str, Any]:
    """
    Synthetically generate a customer profile seeded by account number.
    Using account_number as seed ensures same account always gets
    same synthetic profile — deterministic, not random every run.
    """
    seed = int(hashlib.md5(account_number.encode()).hexdigest(), 16) % (10 ** 8)
    rng = random.Random(seed)

    risk_weights = [0.6, 0.3, 0.1]  # 60% Low, 30% Medium, 10% High
    risk = rng.choices(
        [RiskCategory.Low, RiskCategory.Medium, RiskCategory.High],
        weights=risk_weights
    )[0]

    first_names = ["James", "Sarah", "Ahmed", "Priya", "Chen", "Maria", "David", "Fatima"]
    last_names = ["Smith", "Johnson", "Khan", "Patel", "Li", "Garcia", "Brown", "Ali"]

    full_name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
    occupation = rng.choice(OCCUPATIONS)
    country = rng.choice(COUNTRIES)
    email = f"{full_name.lower().replace(' ', '.')}_{seed}@example.com"

    return {
        "customer_id": account_number,
        "full_name": full_name,
        "occupation": occupation,
        "risk_category": risk,
        "email": email,
        "country": country,
        "account_number": account_number,
        "raw_data": {
            "generated": True,
            "seed_account": account_number
        }
    }


def normalize_customer(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize an externally provided customer profile dict
    into the shape expected by CustomerProfile model.
    Matches API contract section 3.2.
    """
    risk_str = raw.get("risk_category", "Low")
    try:
        risk = RiskCategory(risk_str)
    except ValueError:
        risk = RiskCategory.Low

    return {
        "customer_id": str(raw["customer_id"]),
        "full_name": raw.get("full_name"),
        "occupation": raw.get("occupation"),
        "risk_category": risk,
        "email": raw.get("email"),
        "country": raw.get("country"),
        "account_number": raw.get("account_number"),
        "raw_data": raw
    }


# -------------------------------------------------------
# Transaction Normalization
# -------------------------------------------------------

def normalize_transaction(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize a raw IBM AML row or API payload into
    the shape expected by the Transaction model.
    Matches API contract section 3.1.

    Handles both:
    - IBM AML CSV columns (MessageId, Timestamp, Amount etc.)
    - API contract payload fields (transaction_id, timestamp etc.)
    """

    # Detect if this is IBM AML format or API contract format
    is_ibm_format = "MessageId" in raw or "Account" in raw

    if is_ibm_format:
        transaction_id = str(raw.get("MessageId", str(uuid.uuid4())))
        amount = float(raw.get("Amount", 0.0))
        currency = str(raw.get("Currency", "USD")).upper()
        raw_type = str(raw.get("Transaction Type", "TRANSFER")).upper()
        tx_type = TRANSACTION_TYPE_MAP.get(raw_type, raw_type.lower())
        source_account = str(raw.get("Account", ""))
        destination_account = str(raw.get("Account.1", ""))
        is_flagged = bool(int(raw.get("Is Laundering", 0)))

        # Parse IBM timestamp format: "2022/09/01 00:01"
        raw_ts = raw.get("Timestamp", "")
        try:
            timestamp = datetime.strptime(str(raw_ts), "%Y/%m/%d %H:%M")
        except ValueError:
            try:
                timestamp = datetime.fromisoformat(str(raw_ts))
            except ValueError:
                timestamp = datetime.utcnow()

        customer_id = source_account

    else:
        # API contract format
        transaction_id = str(raw.get("transaction_id", str(uuid.uuid4())))
        amount = float(raw.get("amount", 0.0))
        currency = str(raw.get("currency", "USD")).upper()
        tx_type = str(raw.get("type", "transfer"))
        source_account = raw.get("source_account")
        destination_account = raw.get("destination_account")
        is_flagged = bool(raw.get("is_flagged", False))
        customer_id = str(raw.get("customer_id", ""))

        raw_ts = raw.get("timestamp", "")
        try:
            timestamp = datetime.fromisoformat(str(raw_ts))
        except ValueError:
            timestamp = datetime.utcnow()

    return {
        "transaction_id": transaction_id,
        "customer_id": customer_id,
        "amount": amount,
        "currency": currency,
        "type": tx_type,
        "timestamp": timestamp,
        "source_account": source_account,
        "destination_account": destination_account,
        "is_flagged": is_flagged,
        "raw_data": raw
    }


# -------------------------------------------------------
# Core Ingestion Logic
# -------------------------------------------------------

def upsert_customer(db: Session, customer_data: Dict[str, Any]) -> CustomerProfile:
    """
    Insert customer if not exists, skip if already present.
    Returns the CustomerProfile ORM object.
    """
    existing = db.query(CustomerProfile).filter_by(
        customer_id=customer_data["customer_id"]
    ).first()

    if existing:
        return existing

    customer = CustomerProfile(**customer_data)
    db.add(customer)
    return customer


def upsert_transaction(db: Session, tx_data: Dict[str, Any]) -> Transaction:
    """
    Insert transaction if not exists, skip if already present.
    Returns the Transaction ORM object.
    """
    existing = db.query(Transaction).filter_by(
        transaction_id=tx_data["transaction_id"]
    ).first()

    if existing:
        return existing

    transaction = Transaction(**tx_data)
    db.add(transaction)
    return transaction


def create_case(
    db: Session,
    customer_id: str,
    transaction_ids: List[str],
    source_system: str
) -> Case:
    """
    Create a new Case and link it to the given transactions.
    Returns the Case ORM object.
    """
    ingestion_id = str(uuid.uuid4())

    case = Case(
        customer_id=customer_id,
        status=CaseStatus.ingested,
        ingestion_id=ingestion_id,
        source_system=source_system
    )
    db.add(case)
    db.flush()  # flush to get case_id assigned before linking

    for tx_id in transaction_ids:
        link = CaseTransaction(
            case_id=case.case_id,
            transaction_id=tx_id
        )
        db.add(link)

    return case


def ingest_payload(
    db: Session,
    source_system: str,
    raw_transactions: List[Dict[str, Any]],
    raw_customer: Dict[str, Any]
) -> Tuple[str, str]:
    """
    Full ingestion pipeline for one API request.
    Matches POST /data/ingest contract exactly.

    Steps:
    1. Normalize and upsert customer
    2. Normalize and upsert each transaction
    3. Create a case linking all transactions to customer
    4. Commit and return ingestion_id and case_id

    Returns: (ingestion_id, case_id)
    """
    # Step 1 — Customer
    customer_data = normalize_customer(raw_customer)
    upsert_customer(db, customer_data)

    # Step 2 — Transactions
    transaction_ids = []
    fraud_engine = FraudDetectionEngine()
    
    # Pre-fetch user history and kyc for fraud detection
    # In a real system, this might be optimized or moved to a worker
    user_kyc = {
        'UserID': customer_data['customer_id'],
        'AnnualIncome': customer_data['raw_data'].get('AnnualIncome', 50000), # Default if missing
        'SourceOfIncome': customer_data['raw_data'].get('SourceOfIncome', 'Employment'),
        'AccountOpeningDate': customer_data['raw_data'].get('AccountOpeningDate', '2020-01-01'),
        'OutstandingLoanAmount': customer_data['raw_data'].get('OutstandingLoanAmount', 0)
    }
    
    # Fetch existing transactions for history
    past_transactions = db.query(Transaction).filter(
        (Transaction.customer_id == customer_data['customer_id']) |
        (Transaction.destination_account == customer_data['customer_id'])
    ).all()
    
    user_history = []
    for pt in past_transactions:
        user_history.append({
            'TransactionID': pt.transaction_id,
            'UserID': pt.customer_id,
            'TransactionAmount': float(pt.amount),
            'TransactionType': pt.type,
            'TransactionTimestamp': pt.timestamp.isoformat(),
            'ReceiverID': pt.destination_account,
            'TransactionLocation': pt.raw_data.get('TransactionLocation', 'Unknown') if pt.raw_data else 'Unknown'
        })

    for raw_tx in raw_transactions:
        # Ensure customer_id is set on each transaction
        if "customer_id" not in raw_tx:
            raw_tx["customer_id"] = customer_data["customer_id"]

        tx_data = normalize_transaction(raw_tx)
        tx = upsert_transaction(db, tx_data)
        transaction_ids.append(tx_data["transaction_id"])
        
        # --- AI Fraud Detection Audit ---
        engine_input = {
            'TransactionID': tx.transaction_id,
            'UserID': tx.customer_id,
            'TransactionAmount': float(tx.amount),
            'TransactionType': tx.type,
            'TransactionTimestamp': tx.timestamp.isoformat(),
            'ReceiverID': tx.destination_account,
            'TransactionLocation': tx.raw_data.get('TransactionLocation', 'Unknown') if tx.raw_data else 'Unknown'
        }
        
        fraud_result = fraud_engine.evaluate_transaction(engine_input, user_kyc, user_history)
        
        if fraud_result["FlagStatus"] == "suspicious":
            # 1. Update transaction flagged status if engine says so
            tx.is_flagged = True
            
            # 2. Generate LangChain explanation
            explanation = explanation_service.explain_flag(fraud_result["LoggedReasoning"])
            
            # 3. Store AI Audit
            audit = AIAudit(
                transaction_id=tx.transaction_id,
                reason=explanation,
                confidence=float(fraud_result["FraudRiskScore"]) / 100.0
            )
            db.add(audit)
            
        # Update history for next transaction in same payload
        user_history.append(engine_input)

    # Step 3 — Case
    case = create_case(
        db=db,
        customer_id=customer_data["customer_id"],
        transaction_ids=transaction_ids,
        source_system=source_system
    )

    # Step 4 — Commit
    db.commit()
    db.refresh(case)

    return case.ingestion_id, str(case.case_id)