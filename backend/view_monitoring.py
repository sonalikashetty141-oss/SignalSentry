from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

results = db.query(MonitoringResult).all()

for result in results:
    print("Monitoring ID:", result.id)
    print("API ID:", result.api_id)
    print("Status:", result.status)
    print("HTTP Code:", result.status_code)
    print("Response Time:", result.response_time_ms)
    print("Performance:", result.performance)
    print("Latency Spike:", result.latency_spike)
    print("Anomaly Detected:", result.anomaly_detected)
    print("Checked At:", result.checked_at)
    print("-------------------------")

db.close()