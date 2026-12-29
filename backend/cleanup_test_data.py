from app.database import SessionLocal
from app.models import MonitoringResult

simulated_ids = [
    13, 15, 17, 19, 20, 21, 22,
    24, 25, 26, 27, 29, 30, 31, 32,
    34, 35, 36
]

db = SessionLocal()

try:
    deleted = db.query(MonitoringResult).filter(
        MonitoringResult.id.in_(simulated_ids)
    ).delete(synchronize_session=False)

    db.commit()

    print("Simulated records deleted:", deleted)

finally:
    db.close()