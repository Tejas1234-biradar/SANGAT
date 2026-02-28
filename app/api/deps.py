from app.db.session import SarSystemSession, CaseStoreSession
from sqlalchemy.orm import Session
from typing import Generator


def get_sar_system_db() -> Generator[Session, None, None]:
    db = SarSystemSession()
    try:
        yield db
    finally:
        db.close()


def get_case_store_db() -> Generator[Session, None, None]:
    db = CaseStoreSession()
    try:
        yield db
    finally:
        db.close()