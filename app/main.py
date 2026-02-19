from fastapi import FastAPI
from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api.deps import get_sar_system_db
app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "Container is working 🚀"}

from sqlalchemy import text

@app.get("/test-db")
def test_db(
    sar_db: Session = Depends(get_sar_system_db)
):
    sar_name = sar_db.execute(text("SELECT current_database();")).scalar()

    return {
        "sar_system_connected_to": sar_name
    }