
import httpx
import time
import numpy as np

from sqlalchemy import func
from app.database import SessionLocal
from app.models import MonitoringResult, MonitoredAPI, Incident



def save_monitoring_result(api_id, result):
    db = SessionLocal()
    try:
        monitoring = MonitoringResult(
            api_id=api_id,
            status=result["status"],
            status_code=result.get("status_code"),
            response_time_ms=result.get("response_time_ms"),
            error_message=result.get("error"),
            performance=result.get("performance"),
            latency_spike=result.get("latency_spike", False),
            anomaly_detected=result.get("anomaly_detected", False),
            anomaly_severity=result.get("anomaly_severity", "normal")
        )
        db.add(monitoring)
        db.commit()
    finally:
        db.close()


def classify_performance(response_time):
    if response_time < 1000:
        return "fast"
    elif response_time <= 2000:
        return "slow"
    else:
        return "very_slow"


def detect_latency_spike(response_time, average_time):

    if average_time == 0:
        return False

    return response_time > average_time * 2

def detect_repeated_latency_spikes(api_id, current_latency_spike):

    db = SessionLocal()

    try:
        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).order_by(
            MonitoringResult.id.desc()
        ).limit(4).all()

        spike_count = sum(
            1 for result in results
            if result.latency_spike is True
        )

        if current_latency_spike:
            spike_count += 1

        return spike_count >= 3

    finally:
        db.close()

def get_average_response_time(api_id):
    db = SessionLocal()
    try:
        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id,
            MonitoringResult.response_time_ms.isnot(None)
        ).all()

        if not results:
            return 0

        total = sum(result.response_time_ms for result in results)
        return total / len(results)
    finally:
        db.close()




def check_api(url, api_id=None):
    start_time = time.time()

    try:
        response = httpx.get(url, timeout=10)
        end_time = time.time()

        response_time = (end_time - start_time) * 1000
        performance = classify_performance(response_time)

        average_time = 0
        latency_spike = False
        anomaly_detected = False
        anomaly_severity = "normal"

        if api_id is not None:
            average_time, std_dev = get_historical_statistics(api_id)

            latency_spike = detect_latency_spike(
                response_time, average_time
            )

            repeated_latency_spike = detect_repeated_latency_spikes(
                api_id, latency_spike
            )

            anomaly_detected = detect_anomaly(
                response_time, average_time, std_dev
            )

            anomaly_severity = classify_anomaly_severity(
                response_time, average_time, std_dev
            )

            if repeated_latency_spike:
                anomaly_detected = True
                if anomaly_severity == "normal":
                    anomaly_severity = "warning"

        status = (
            "online" if response.status_code < 400 else "http_error"
        )

        result = {
            "url": url,
            "status": status,
            "status_code": response.status_code,
            "response_time_ms": round(response_time, 2),
            "performance": performance,
            "latency_spike": latency_spike,
            "anomaly_detected": anomaly_detected,
            "anomaly_severity": anomaly_severity
        }

        if api_id is not None:
            db = SessionLocal()

            try:
                api = db.query(MonitoredAPI).filter(
                    MonitoredAPI.id == api_id
                ).first()

                if api is not None:
                    api.status = status
                    db.commit()

            finally:
                db.close()

            save_monitoring_result(api_id, result)
            save_or_update_incident(api_id)

        return result

    except httpx.RequestError as error:
        result = {
            "url": url,
            "status": "offline",
            "error": str(error)
        }

        if api_id is not None:
            db = SessionLocal()

            try:
                api = db.query(MonitoredAPI).filter(
                    MonitoredAPI.id == api_id
                ).first()

                if api is not None:
                    api.status = "offline"
                    db.commit()

            finally:
                db.close()

            save_monitoring_result(api_id, result)
            save_or_update_incident(api_id)
        return result



def get_recent_monitoring_results(api_id):
    db = SessionLocal()

    try:
        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).order_by(
            MonitoringResult.id.desc()
        ).limit(10).all()

        return results

    finally:
        db.close()

def count_consecutive_failures(api_id):

    results = get_recent_monitoring_results(api_id)

    failure_count = 0

    for result in results:
        if result.status in ["offline", "http_error"]:
            failure_count += 1
        else:
            break

    return failure_count


def get_latest_anomaly_severity(api_id):
    db = SessionLocal()
    try:
        result = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).order_by(
            MonitoringResult.id.desc()
        ).first()

        if result:
            return result.anomaly_severity

        return "normal"
    finally:
        db.close()


def generate_incident_alert(api_id):

    failure_count = count_consecutive_failures(api_id)
    anomaly_severity = get_latest_anomaly_severity(api_id)

    if failure_count >= 3 or anomaly_severity == "critical":
        severity = "critical"
        message = "Critical incident detected: Multiple API failures or critical latency anomaly."

    elif failure_count == 2 or anomaly_severity == "warning":
        severity = "warning"
        message = "Warning: Consecutive API failures or unusual latency detected."

    elif failure_count == 1:
        severity = "warning"
        message = "Warning: API has failed its latest check."

    else:
        severity = "normal"
        message = "API is operating normally."

    return {
        "api_id": api_id,
        "failure_count": failure_count,
        "anomaly_severity": anomaly_severity,
        "severity": severity,
        "message": message
    }

def calculate_api_reliability(api_id):
    results = get_recent_monitoring_results(api_id)

    if not results:
        return 0

    total_checks = len(results)
    successful_checks = sum(
        1 for result in results if result.status == "online"
    )

    return round((successful_checks / total_checks) * 100, 2)


def generate_incident_summary(api_id):

    failure_count = count_consecutive_failures(api_id)
    reliability = calculate_api_reliability(api_id)
    anomaly_severity = get_latest_anomaly_severity(api_id)

    if failure_count >= 3 or anomaly_severity == "critical":
        severity = "critical"
        summary = f"Critical incident: {failure_count} consecutive API failures or critical latency anomaly detected."

    elif failure_count >= 1 or anomaly_severity == "warning":
        severity = "warning"
        summary = f"Warning incident: {failure_count} consecutive API failures or unusual latency detected."

    else:
        severity = "normal"
        summary = "API is currently operating normally."

    return {
        "api_id": api_id,
        "consecutive_failures": failure_count,
        "reliability": reliability,
        "anomaly_severity": anomaly_severity,
        "incident_severity": severity,
        "summary": summary
    }


def calculate_standard_deviation(response_times):
    if not response_times:
        return 0

    return round(float(np.std(response_times)), 2)


def detect_anomaly(response_time, average_time, std_dev):

    if average_time == 0:
        return False

    if std_dev == 0:
        return response_time > average_time * 2

    z_score = (response_time - average_time) / std_dev

    return z_score > 3

def get_response_times(api_id):

    db = SessionLocal()

    try:
        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id,
            MonitoringResult.response_time_ms.isnot(None),
            MonitoringResult.anomaly_detected == False
        ).order_by(
            MonitoringResult.id.desc()
        ).limit(20).all()

        return [
            result.response_time_ms
            for result in reversed(results)
        ]

    finally:
        db.close()


def get_historical_statistics(api_id):
    response_times = get_response_times(api_id)

    if len(response_times) < 5:
        return 0, 0

    average_time = float(np.mean(response_times))
    std_dev = calculate_standard_deviation(response_times)

    return round(average_time, 2), std_dev


def classify_anomaly_severity(response_time, average_time, std_dev):

    if average_time == 0:
        return "normal"

    if std_dev == 0:
        if response_time > average_time * 2:
            return "critical"
        return "normal"

    z_score = (response_time - average_time) / std_dev

    if z_score > 5:
        return "critical"

    elif z_score > 3:
        return "warning"

    else:
        return "normal"

def get_anomaly_statistics(api_id):
    db = SessionLocal()
    try:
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

        return {
            "api_id": api_id,
            "total_checks": total_checks,
            "total_anomalies": total_anomalies,
            "normal_checks": normal_count,
            "warning_anomalies": warning_count,
            "critical_anomalies": critical_count,
            "anomaly_percentage": round(anomaly_percentage, 2)
        }
    finally:
        db.close()


def get_anomaly_history(api_id):
    db = SessionLocal()
    try:
        anomalies = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id,
            MonitoringResult.anomaly_detected == True
        ).order_by(
            MonitoringResult.checked_at.desc()
        ).all()

        return [
            {
                "id": result.id,
                "status": result.status,
                "response_time_ms": result.response_time_ms,
                "anomaly_severity": result.anomaly_severity,
                "checked_at": result.checked_at
            }
            for result in anomalies
        ]
    finally:
        db.close()



def get_response_time_analytics(api_id):
    db = SessionLocal()

    try:
        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).all()

        total_checks = len(results)

        response_times = [
            result.response_time_ms
            for result in results
            if result.response_time_ms is not None
        ]

        response_time_checks = len(response_times)

        average_time = (
            round(sum(response_times) / response_time_checks, 2)
            if response_time_checks > 0 else 0
        )

        minimum_time = min(response_times) if response_times else 0
        maximum_time = max(response_times) if response_times else 0

        fast_checks = sum(
            1 for result in results
            if result.performance == "fast"
        )

        slow_checks = sum(
            1 for result in results
            if result.performance == "slow"
        )

        very_slow_checks = sum(
            1 for result in results
            if result.performance == "very_slow"
        )

        return {
            "api_id": api_id,
            "total_checks": total_checks,
            "response_time_checks": response_time_checks,
            "average_response_time_ms": average_time,
            "minimum_response_time_ms": round(minimum_time, 2),
            "maximum_response_time_ms": round(maximum_time, 2),
            "fast_checks": fast_checks,
            "slow_checks": slow_checks,
            "very_slow_checks": very_slow_checks
        }

    finally:
        db.close()


def get_api_health_summary(api_id):

    db = SessionLocal()

    try:
        api = db.query(MonitoredAPI).filter(
            MonitoredAPI.id == api_id
        ).first()

        if api is None:
            return None

        results = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).all()

        total_checks = len(results)

        successful_checks = sum(
            1 for result in results
            if result.status == "online"
        )

        reliability = (
            round((successful_checks / total_checks) * 100, 2)
            if total_checks > 0 else 0
        )

        if api.status == "online" and reliability >= 95:
            health = "healthy"
        elif api.status == "online" and reliability >= 80:
            health = "warning"
        else:
            health = "critical"

        return {
            "api_id": api.id,
            "api_name": api.name,
            "status": api.status,
            "uptime_percentage": reliability,
            "total_checks": total_checks,
            "health": health
        }

    finally:
        db.close()


def save_or_update_incident(api_id):

    alert = generate_incident_alert(api_id)

    db = SessionLocal()

    try:
        incident = db.query(Incident).filter(
            Incident.api_id == api_id,
            Incident.status == "open"
        ).first()

        if alert["severity"] == "normal":

            if incident:
                incident.status = "resolved"

            db.commit()

            return {
                "message": "No active incident",
                "severity": "normal"
            }

        if incident:

            incident.severity = alert["severity"]
            incident.message = alert["message"]
            incident.failure_count = alert["failure_count"]

        else:

            incident = Incident(
                api_id=api_id,
                severity=alert["severity"],
                message=alert["message"],
                status="open",
                failure_count=alert["failure_count"]
            )

            db.add(incident)

        db.commit()
        db.refresh(incident)

        return {
            "id": incident.id,
            "api_id": incident.api_id,
            "severity": incident.severity,
            "message": incident.message,
            "status": incident.status,
            "failure_count": incident.failure_count
        }

    finally:
        db.close()
