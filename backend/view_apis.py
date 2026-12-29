
from app.database import SessionLocal
from app.models import MonitoredAPI

# Open database session
db = SessionLocal()

# Retrieve all API records
apis = db.query(MonitoredAPI).all()

# Display API records
for api in apis:
    print("ID:", api.id)
    print("Name:", api.name)
    print("URL:", api.url)
    print("Status:", api.status)
    print("----------------------")

# Close database session
db.close()
