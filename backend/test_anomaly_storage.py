from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    test_record = MonitoringResult(
        api_id=1,
        status="online",
        status_code=200,
        response_time_ms=3000,
        performance="very_slow",
        latency_spike=True,
        anomaly_detected=True
    )

    db.add(test_record)
    db.commit()

    print("Test anomaly record saved successfully!")

finally:
    db.close()