from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    alerts = db.query(MonitoringResult).filter(
        MonitoringResult.latency_spike == True
    ).all()

    if not alerts:
        print("No latency spike alerts found.")

    for alert in alerts:
        print("ALERT DETECTED!")
        print("Monitoring ID:", alert.id)
        print("API ID:", alert.api_id)
        print("Response Time:", alert.response_time_ms, "ms")
        print("Performance:", alert.performance)
        print("Checked At:", alert.checked_at)
        print("--------------------------")

finally:
    db.close()