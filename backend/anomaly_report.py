from app.database import SessionLocal
from app.models import MonitoringResult

db = SessionLocal()

try:
    api_id = 1

    total_checks = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id
    ).count()

    anomalies = db.query(MonitoringResult).filter(
        MonitoringResult.api_id == api_id,
        MonitoringResult.anomaly_detected == True
    ).order_by(
        MonitoringResult.id.desc()
    ).all()

    warning_count = sum(
        1 for record in anomalies
        if record.anomaly_severity == "warning"
    )

    critical_count = sum(
        1 for record in anomalies
        if record.anomaly_severity == "critical"
    )

    print("\n========== SIGNALSENTRY ANOMALY REPORT ==========")
    print("API ID:", api_id)
    print("Total Monitoring Checks:", total_checks)
    print("Total Anomalies:", len(anomalies))
    print("Warning Anomalies:", warning_count)
    print("Critical Anomalies:", critical_count)

    if anomalies:
        print("\nANOMALY DETAILS")
        print("--------------------------------")

        for record in anomalies:
            print("Monitoring ID:", record.id)
            print("Response Time:", record.response_time_ms, "ms")
            print("Severity:", record.anomaly_severity)
            print("Checked At:", record.checked_at)
            print("--------------------------------")

    else:
        print("\nNo anomalies detected.")

    print("================================================")

finally:
    db.close()