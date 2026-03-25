import requests
import time
from sqlalchemy.orm import Session
from models.customer import Customer

def fetch_with_retry(url, retries=3, delay=2):
    for attempt in range(retries):
        try:
            res = requests.get(url)
            res.raise_for_status()
            return res.json()
        except Exception as e:
            if attempt == retries - 1:
                raise e
            time.sleep(delay)

def fetch_all_data():
    page = 1
    all_data = []

    while True:
        url = f"http://mock-server:5000/api/customers?page={page}&limit=10"
        data = fetch_with_retry(url)

        all_data.extend(data["data"])

        if len(data["data"]) < 10:
            break

        page += 1

    return all_data

def upsert_data(db: Session, records):
    count = 0
    for r in records:
        existing = db.query(Customer).filter_by(customer_id=r["customer_id"]).first()

        if existing:
            for key, value in r.items():
                setattr(existing, key, value)
        else:
            db.add(Customer(**r))

        count += 1

    db.commit()
    return count
