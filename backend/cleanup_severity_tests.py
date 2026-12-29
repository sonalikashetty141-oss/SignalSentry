from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    test_ids = [50, 51]

    deleted = db.query(MonitoringResult).filter(
        MonitoringResult.id.in_(test_ids)
    ).delete(synchronize_session=False)

    db.commit()

    print("Deleted test records:", deleted)

finally:
    db.close()