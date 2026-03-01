import os
from dotenv import load_dotenv
from typing import Optional

# try to load .env from project root; load_dotenv ignores missing files by default
load_dotenv()

# helper for required env

def _get_required(name: str, fallback: Optional[str] = None) -> str:
    """Return the value of an environment variable or raise a helpful error."""
    val = os.getenv(name)
    if not val:
        if fallback:
            return fallback
        raise RuntimeError(f"required environment variable '{name}' is not set")
    return val

# the project previously had CASE_STORE_URL; keep compatibility by
# using it as a fallback if CASE_STORE_DB_URL is missing
CASE_STORE_DB_URL: str = os.getenv("CASE_STORE_DB_URL") or os.getenv("CASE_STORE_URL")
if not CASE_STORE_DB_URL:
    raise RuntimeError("CASE_STORE_DB_URL must be configured in the environment or .env file")

# SAR system DB is currently hardcoded but we can also allow override
default_sar = "postgresql://postgres:postgres@internal_db:5432/internal_db"
SAR_SYSTEM_DB_URL: str = os.getenv("SAR_SYSTEM_DB_URL", default_sar)

INTERNAL_DB_URL: str = os.getenv("INTERNAL_DB_URL", "postgresql://postgres:postgres@internal_db:5432/internal_db")

