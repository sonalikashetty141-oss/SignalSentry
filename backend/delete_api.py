
from app.database import SessionLocal
from app.models import MonitoredAPI

# Open database session
db = SessionLocal()

# Find the API with ID 1
api = db.query(MonitoredAPI).filter(
    MonitoredAPI.id == 1
).first()

# Delete the API record
if api:
    db.delete(api)
    db.commit()
    print("API deleted successfully!")
else:
    print("API not found!")

# Close database session
db.close()
