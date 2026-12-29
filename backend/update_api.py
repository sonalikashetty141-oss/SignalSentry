
from app.database import SessionLocal
from app.models import MonitoredAPI

# Open database session
db = SessionLocal()

# Find the API with ID 1
api = db.query(MonitoredAPI).filter(
    MonitoredAPI.id == 1
).first()

# Update its status
if api:
    api.status = "active"
    db.commit()
    db.refresh(api)

    print("API updated successfully!")
    print("Name:", api.name)
    print("New Status:", api.status)
else:
    print("API not found!")

# Close database session
db.close()
