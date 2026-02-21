import os
from dotenv import load_dotenv

load_dotenv()

SAR_SYSTEM_DB_URL = os.getenv("SAR_SYSTEM_DB_URL")
