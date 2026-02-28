import os
from dotenv import load_dotenv

load_dotenv()

SAR_SYSTEM_DB_URL = os.getenv("SAR_SYSTEM_DB_URL")
INTERNAL_DB_URL = "postgresql://postgres:postgres@internal_db:5432/internal_db"
CASE_STORE_DB_URL = os.getenv("CASE_STORE_DB_URL")

