
from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    api_id = 1

    total_checks = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id
    ).count()

    total_anomalies = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True
    ).count()

    normal_checks = total_checks - total_anomalies

    anomaly_percentage = 0

    if total_checks > 0:
        anomaly_percentage = (
            total_anomalies / total_checks
        ) * 100

    print("SIGNALSENTRY ANOMALY SUMMARY")
    print("-----------------------------")
    print("API ID:", api_id)
    print("Total Checks:", total_checks)
    print("Total Anomalies:", total_anomalies)
    print("Normal Checks:", normal_checks)
    print("Anomaly Percentage:", round(anomaly_percentage, 2), "%")

finally:
    db.close()
