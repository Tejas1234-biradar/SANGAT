# schemas/transaction.py

from pydantic import BaseModel
from typing import Optional

class Transaction(BaseModel):
    tid: str
    uid: str
    receiver_id: str
    transaction_amount: float
    loan_amount: Optional[float] = None
    salary: Optional[float] = None
    account_type: str  # savings | current | fd