from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    test_record = db.query(MonitoringResult).filter(
        MonitoringResult.id == 40
    ).first()

    if test_record:
        db.delete(test_record)
        db.commit()
        print("Test anomaly record deleted successfully!")
    else:
        print("Test record not found!")

finally:
    db.close()