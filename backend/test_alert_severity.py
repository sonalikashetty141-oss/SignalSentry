from app.database import SessionLocal
from app.models import MonitoringResult
from app.services.api_monitor import generate_incident_alert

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
    print("Critical test record ID:", test_record.id)

finally:
    db.close()

print("WARNING ALERT TEST:")
print(generate_incident_alert(1))