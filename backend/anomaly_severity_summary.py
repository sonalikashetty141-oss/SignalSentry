
from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    api_id = 1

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

    total_anomalies = warning_count + critical_count

    print("\nSIGNALSENTRY SEVERITY DISTRIBUTION")
    print("-----------------------------------")
    print("API ID:", api_id)
    print("Total Anomalies:", total_anomalies)
    print("Warning:", warning_count)
    print("Critical:", critical_count)

    if total_anomalies > 0:
        warning_percentage = (warning_count / total_anomalies) * 100
        critical_percentage = (critical_count / total_anomalies) * 100

        print("Warning Percentage:", round(warning_percentage, 2), "%")
        print("Critical Percentage:", round(critical_percentage, 2), "%")

    else:
        print("No severity distribution available.")

finally:
    db.close()
