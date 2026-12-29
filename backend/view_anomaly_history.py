
from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    api_id = 1

    anomalies = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True
    ).order_by(
        MonitoringResult.id.desc()
    ).all()

    if not anomalies:
        print("No anomaly history found for API ID:", api_id)

    else:
        print("\nSIGNALSENTRY ANOMALY HISTORY")
        print("-----------------------------")
        print("API ID:", api_id)

        for record in anomalies:
            print("Monitoring ID:", record.id)
            print("Response Time:", record.response_time_ms, "ms")
            print("Severity:", record.anomaly_severity)
            print("Checked At:", record.checked_at)
            print("-----------------------------")

finally:
    db.close()
