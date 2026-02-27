from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import SAR_SYSTEM_DB_URL, INTERNAL_DB_URL


# SAR DB
sar_system_engine = create_engine(SAR_SYSTEM_DB_URL)
SarSystemSession = sessionmaker(autocommit=False, autoflush=False, bind=sar_system_engine)

def get_sar_db():
    db = SarSystemSession()
    try:
        yield db
    finally:
        db.close()


# INTERNAL DB
internal_engine = create_engine(INTERNAL_DB_URL)
InternalSession = sessionmaker(autocommit=False, autoflush=False, bind=internal_engine)

def get_internal_db():
    db = InternalSession()
    try:
        yield db
    finally:
        db.close()