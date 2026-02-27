from fastapi import FastAPI
from app.api.routes import get_data_from_case_store

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "Container is working 🚀"}

app.include_router(get_data_from_case_store.router)