from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.api.deps import get_sar_system_db, get_case_store_db
from app.api.routes import cases
from app.api.routes import get_data_from_case_store

app = FastAPI(
    title="SANGAT - SAR Narrative Generator",
    version="1.0.0"
)

# Register routers
app.include_router(cases.router, prefix="/data", tags=["Case Store"])
app.include_router(get_data_from_case_store.router)


@app.get("/")
def read_root():
    return {"status": "Container is working 🚀"}


@app.get("/test-db")
def test_db(
    sar_db: Session = Depends(get_sar_system_db)
):
    db_name = sar_db.execute(text("SELECT current_database();")).scalar()
    return {"sar_system_connected_to": db_name}


@app.get("/test-case-store-db")
def test_case_store_db(
    case_db: Session = Depends(get_case_store_db)
):
    db_name = case_db.execute(text("SELECT current_database();")).scalar()
    return {"case_store_connected_to": db_name}


@app.get("/test-tables")
def test_tables(
    case_db: Session = Depends(get_case_store_db)
):
    tables = case_db.execute(text("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)).fetchall()
    return {
        "tables_found": [row[0] for row in tables],
        "expected": ["case_transactions", "cases", "customer_profiles", "transactions"]
    }