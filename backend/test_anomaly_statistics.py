from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    warning_test = MonitoringResult(
        api_id=1,
        status="online",
        response_time_ms=2500,
        anomaly_detected=True,
        anomaly_severity="warning"
    )

    critical_test = MonitoringResult(
        api_id=1,
        status="online",
        response_time_ms=5000,
        anomaly_detected=True,
        anomaly_severity="critical"
    )

    db.add(warning_test)
    db.add(critical_test)
    db.commit()

    print("Test anomalies inserted successfully!")
    print("Warning Test ID:", warning_test.id)
    print("Critical Test ID:", critical_test.id)

finally:
    db.close()