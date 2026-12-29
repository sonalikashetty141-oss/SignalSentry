
from app.database import SessionLocal
from app.models import MonitoredAPI

# Create a database session
db = SessionLocal()

# Create a new API record
new_api = MonitoredAPI(
    name="Google",
    url="https://www.google.com"
)

# Add the record to the database
db.add(new_api)

# Save the record
db.commit()

# Get the saved record
db.refresh(new_api)

print("API added successfully!")
print("API ID:", new_api.id)
print("API Name:", new_api.name)
print("API URL:", new_api.url)
print("API Status:", new_api.status)

# Close the database session
db.close()
