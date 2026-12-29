from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    anomalies = db.query(MonitoringResult).filter(
        MonitoringResult.anomaly_detected == True
    ).order_by(
        MonitoringResult.id.desc()
    ).all()

    if not anomalies:
        print("No anomalies detected!")

    for result in anomalies:
        print("ANOMALY DETECTED!")
        print("Monitoring ID:", result.id)
        print("API ID:", result.api_id)
        print("Response Time:", result.response_time_ms, "ms")
        print("Status:", result.status)
        print("Latency Spike:", result.latency_spike)
        print("Checked At:", result.checked_at)
        print("-------------------------")

finally:
    db.close()