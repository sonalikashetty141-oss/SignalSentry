from app.database import SessionLocal
from app.models import MonitoringResult
from sqlalchemy import func

db = SessionLocal()

try:
    api_id = 1

    daily_trends = db.query(
        func.date(MonitoringResult.checked_at).label("date"),
        func.count(MonitoringResult.id).label("anomaly_count")
    ).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True
    ).group_by(
        func.date(MonitoringResult.checked_at)
    ).order_by(
        func.date(MonitoringResult.checked_at)
    ).all()

    print("\nSIGNALSENTRY DAILY ANOMALY TRENDS")
    print("----------------------------------")
    print("API ID:", api_id)

    if not daily_trends:
        print("No anomaly trends available.")

    else:
        for trend in daily_trends:
            print("Date:", trend.date)
            print("Anomalies:", trend.anomaly_count)
            print("----------------------------------")

finally:
    db.close()
