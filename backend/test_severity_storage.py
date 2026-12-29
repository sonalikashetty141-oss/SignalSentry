from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    test_record = MonitoringResult(
        api_id=1,
        status="online",
        status_code=200,
        response_time_ms=1400,
        performance="slow",
        latency_spike=True,
        anomaly_detected=True,
        anomaly_severity="critical"
    )

    db.add(test_record)
    db.commit()
    db.refresh(test_record)

    print("Test record saved!")
    print("ID:", test_record.id)
    print("Anomaly detected:", test_record.anomaly_detected)
    print("Severity:", test_record.anomaly_severity)

finally:
    db.close()