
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

    warning_count = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True,
        MonitoringResult.anomaly_severity == "warning"
    ).count()

    critical_count = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True,
        MonitoringResult.anomaly_severity == "critical"
    ).count()

    normal_count = total_checks - total_anomalies

    anomaly_percentage = (
        (total_anomalies / total_checks) * 100
        if total_checks > 0 else 0
    )

    print("\nSIGNALSENTRY ANOMALY STATISTICS")
    print("--------------------------------")
    print("API ID:", api_id)
    print("Total Checks:", total_checks)
    print("Total Anomalies:", total_anomalies)
    print("Normal Checks:", normal_count)
    print("Warning Anomalies:", warning_count)
    print("Critical Anomalies:", critical_count)
    print("Anomaly Percentage:", round(anomaly_percentage, 2), "%")

finally:
    db.close()
