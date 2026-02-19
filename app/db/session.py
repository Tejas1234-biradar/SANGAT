from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import  SAR_SYSTEM_DB_URL

sar_system_engine = create_engine(SAR_SYSTEM_DB_URL)



SarSystemSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=sar_system_engine
)
