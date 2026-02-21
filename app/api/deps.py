from app.db.session import  SarSystemSession

def get_sar_system_db():
    db = SarSystemSession()
    try:
        yield db
    finally:
        db.close()
