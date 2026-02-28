from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import SAR_SYSTEM_DB_URL, CASE_STORE_DB_URL, INTERNAL_DB_URL

# Import models to register them with Base
import app.db.models  # noqa: F401

# SAR DB
sar_system_engine = create_engine(SAR_SYSTEM_DB_URL)
SarSystemSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=sar_system_engine
)

# Case Store DB
case_store_engine = create_engine(CASE_STORE_DB_URL)
CaseStoreSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=case_store_engine
)

# Internal DB
internal_engine = create_engine(INTERNAL_DB_URL)
InternalSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=internal_engine
)

def get_internal_db():
    db = InternalSession()
    try:
        yield db
    finally:
        db.close()