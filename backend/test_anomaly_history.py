from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    test_record = MonitoringResult(
        api_id=1,
        status="online",
        status_code=200,
        response_time_ms=2500,
        performance="very_slow",
        latency_spike=True,
        anomaly_detected=True,
        anomaly_severity="warning"
    )

    db.add(test_record)
    db.commit()
    db.refresh(test_record)

    print("Test anomaly created!")
    print("Monitoring ID:", test_record.id)
    print("Severity:", test_record.anomaly_severity)

finally:
    db.close()