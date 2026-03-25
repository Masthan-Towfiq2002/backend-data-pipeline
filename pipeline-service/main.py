from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models.customer import Base, Customer
from services.ingestion import fetch_all_data, upsert_data
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Data Pipeline API",
    description="Ingests customer data from Flask API into PostgreSQL",
    version="2.0.0"
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pipeline-service"}

@app.post("/api/ingest", summary="Ingest data from Flask API")
def ingest(db: Session = Depends(get_db)):
    logger.info("Starting ingestion")
    data = fetch_all_data()
    count = upsert_data(db, data)
    logger.info(f"Ingestion complete: {count} records")

    return {
        "status": "success",
        "records_processed": count,
        "source": "flask-api",
        "pipeline": "fastapi-ingestion"
    }

@app.get("/api/customers", summary="Get paginated customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    offset = (page - 1) * limit
    return db.query(Customer).offset(offset).limit(limit).all()

@app.get("/api/customers/{id}")
def get_customer(id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter_by(customer_id=id).first()
    if not customer:
        raise HTTPException(status_code=404)
    return customer
