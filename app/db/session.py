from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import SAR_SYSTEM_DB_URL, CASE_STORE_DB_URL

# Import models to register them with Base
import app.db.models  # noqa: F401

# SAR DB
if SAR_SYSTEM_DB_URL is None:
    raise RuntimeError("SAR_SYSTEM_DB_URL is not configured")
sar_system_engine = create_engine(SAR_SYSTEM_DB_URL)
SarSystemSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=sar_system_engine
)

# Case Store DB
if CASE_STORE_DB_URL is None:
    raise RuntimeError("CASE_STORE_DB_URL is not configured")
case_store_engine = create_engine(CASE_STORE_DB_URL)
CaseStoreSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=case_store_engine
)
