
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException

# Database imports
from app.database import engine, Base, SessionLocal
from app import models
from app.models import MonitoredAPI, MonitoringResult, Incident

# Service imports
from app.services.api_monitor import get_response_time_analytics
from app.services.api_monitor import get_api_health_summary
from app.services.api_monitor import calculate_api_reliability
from app.services.api_monitor import generate_incident_summary
from app.services.api_monitor import get_anomaly_statistics
from app.services.api_monitor import get_anomaly_history
from app.services.api_monitor import check_api


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="SignalSentry",
    description="AI-Powered API Reliability Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SignalSentry!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SignalSentry"
    }


@app.post("/apis")
def create_api(name: str, url: str):
    db = SessionLocal()

    try:
        existing_api = db.query(MonitoredAPI).filter(
            MonitoredAPI.url == url
        ).first()

        if existing_api:
            raise HTTPException(
                status_code=400,
                detail="API URL already exists"
            )

        new_api = MonitoredAPI(
            name=name,
            url=url,
            status="unknown"
        )

        db.add(new_api)
        db.commit()
        db.refresh(new_api)

        return {
            "message": "API added successfully",
            "id": new_api.id,
            "name": new_api.name,
            "url": new_api.url,
            "status": new_api.status
        }

    finally:
        db.close()


@app.get("/apis")
def get_all_apis():
    db = SessionLocal()

    try:
        apis = db.query(MonitoredAPI).all()

        return [
            {
                "id": api.id,
                "name": api.name,
                "url": api.url,
                "status": api.status
            }
            for api in apis
        ]

    finally:
        db.close()


# MANUAL API MONITORING
@app.post("/apis/{api_id}/check")
def manually_check_api(api_id: int):
    db = SessionLocal()

    try:
        api = db.query(MonitoredAPI).filter(
            MonitoredAPI.id == api_id
        ).first()

        if api is None:
            raise HTTPException(
                status_code=404,
                detail="API not found"
            )

        result = check_api(api.url, api.id)

        return {
            "message": "API check completed successfully",
            "api_id": api.id,
            "name": api.name,
            "result": result
        }

    finally:
        db.close()


# API STATUS FILTERING
# Keep this BEFORE /apis/{api_id}
@app.get("/apis/filter")
def filter_apis(status: str):
    db = SessionLocal()

    try:
        apis = db.query(MonitoredAPI).filter(
            MonitoredAPI.status == status
        ).all()

        return [
            {
                "id": api.id,
                "name": api.name,
                "url": api.url,
                "status": api.status
            }
            for api in apis
        ]

    finally:
        db.close()


@app.get("/apis/{api_id}")
def get_api_details(api_id: int):
    db = SessionLocal()

    try:
        api = db.query(MonitoredAPI).filter(
            MonitoredAPI.id == api_id
        ).first()

        if api is None:
            return {"error": "API not found"}

        return {
            "id": api.id,
            "name": api.name,
            "url": api.url,
            "status": api.status,
            "created_at": api.created_at
        }

    finally:
        db.close()


@app.get("/apis/{api_id}/history")
def get_api_history(api_id: int):
    db = SessionLocal()

    try:
        history = db.query(MonitoringResult).filter(
            MonitoringResult.api_id == api_id
        ).order_by(
            MonitoringResult.checked_at.desc()
        ).all()

        return [
            {
                "id": result.id,
                "status": result.status,
                "status_code": result.status_code,
                "response_time_ms": result.response_time_ms,
                "performance": result.performance,
                "latency_spike": result.latency_spike,
                "anomaly_detected": result.anomaly_detected,
                "anomaly_severity": result.anomaly_severity,
                "checked_at": result.checked_at
            }
            for result in history
        ]

    finally:
        db.close()


@app.get("/apis/{api_id}/reliability")
def get_api_reliability(api_id: int):
    reliability = calculate_api_reliability(api_id)

    return {
        "api_id": api_id,
        "reliability_percentage": reliability
    }


@app.get("/apis/{api_id}/incident-summary")
def get_api_incident_summary(api_id: int):

    summary = generate_incident_summary(api_id)

    if summary is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    return summary


@app.get("/apis/{api_id}/incident-summary")
def get_api_incident_summary(api_id: int):

    summary = generate_incident_summary(api_id)

    if summary is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    return summary


@app.get("/apis/{api_id}/investigation-report")
def get_api_investigation_report(api_id: int):

    health = get_api_health_summary(api_id)

    if health is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    incident = generate_incident_summary(api_id)
    anomalies = get_anomaly_statistics(api_id)

    return {
        "api_health": health,
        "incident_summary": incident,
        "anomaly_statistics": anomalies
    }


@app.get("/apis/{api_id}/incidents")
def get_api_incidents(api_id: int):
    summary = generate_incident_summary(api_id)
    return summary


@app.get("/apis/{api_id}/anomaly-statistics")
def get_api_anomaly_statistics(api_id: int):
    statistics = get_anomaly_statistics(api_id)
    return statistics


@app.get("/apis/{api_id}/anomaly-history")
def get_api_anomaly_history(api_id: int):
    history = get_anomaly_history(api_id)
    return history


@app.get("/dashboard/overview")
def dashboard_overview():
    db = SessionLocal()

    try:
        total_apis = db.query(MonitoredAPI).count()

        online_apis = db.query(MonitoredAPI).filter(
            MonitoredAPI.status == "online"
        ).count()

        offline_apis = db.query(MonitoredAPI).filter(
            MonitoredAPI.status == "offline"
        ).count()

        http_error_apis = db.query(MonitoredAPI).filter(
            MonitoredAPI.status == "http_error"
        ).count()

        unknown_apis = db.query(MonitoredAPI).filter(
            MonitoredAPI.status == "unknown"
        ).count()

        total_checks = db.query(MonitoringResult).count()

        successful_checks = db.query(MonitoringResult).filter(
            MonitoringResult.status == "online"
        ).count()

        total_anomalies = db.query(MonitoringResult).filter(
            MonitoringResult.anomaly_detected == True
        ).count()

        uptime_percentage = (
            round((successful_checks / total_checks) * 100, 2)
            if total_checks > 0 else 0
        )

        health_counts = {
            "healthy": 0,
            "warning": 0,
            "critical": 0
        }

        apis = db.query(MonitoredAPI).all()

        for api in apis:
            summary = get_api_health_summary(api.id)

            if summary:
                health_counts[summary["health"]] += 1

        return {
            "total_apis": total_apis,
            "online_apis": online_apis,
            "offline_apis": offline_apis,
            "http_error_apis": http_error_apis,
            "unknown_apis": unknown_apis,
            "total_checks": total_checks,
            "successful_checks": successful_checks,
            "total_anomalies": total_anomalies,
            "uptime_percentage": uptime_percentage,
            "healthy_apis": health_counts["healthy"],
            "warning_apis": health_counts["warning"],
            "critical_apis": health_counts["critical"]
        }

    finally:
        db.close()


@app.get("/apis/{api_id}/response-time-analytics")
def api_response_time_analytics(api_id: int):
    analytics = get_response_time_analytics(api_id)
    return analytics


@app.get("/dashboard/{api_id}")
def get_api_dashboard(api_id: int):
    db = SessionLocal()

    try:
        api = db.query(MonitoredAPI).filter(
            MonitoredAPI.id == api_id
        ).first()

        if api is None:
            raise HTTPException(
                status_code=404,
                detail="API not found"
            )

        return {
            "api_id": api_id,
            "reliability": calculate_api_reliability(api_id),
            "incident_summary": generate_incident_summary(api_id),
            "anomaly_statistics": get_anomaly_statistics(api_id),
            "response_time_analytics": get_response_time_analytics(api_id)
        }

    finally:
        db.close()


@app.get("/apis/{api_id}/health-summary")
def api_health_summary(api_id: int):
    summary = get_api_health_summary(api_id)

    if summary is None:
        raise HTTPException(
            status_code=404,
            detail="API not found"
        )

    return summary


# INCIDENT MANAGEMENT

@app.get("/incidents")
def get_all_incidents(
    status: str | None = None,
    severity: str | None = None
):
    db = SessionLocal()

    try:
        query = db.query(Incident)

        if status:
            query = query.filter(
                Incident.status == status.lower()
            )

        if severity:
            query = query.filter(
                Incident.severity == severity.lower()
            )

        incidents = query.order_by(
            Incident.created_at.desc()
        ).all()

        return [
            {
                "id": incident.id,
                "api_id": incident.api_id,
                "severity": incident.severity,
                "message": incident.message,
                "status": incident.status,
                "failure_count": incident.failure_count,
                "created_at": incident.created_at,
                "updated_at": incident.updated_at
            }
            for incident in incidents
        ]

    finally:
        db.close()


# STATIC INCIDENT ROUTES MUST COME BEFORE /incidents/{incident_id}

@app.get("/incidents/statistics")
def get_incident_statistics():
    db = SessionLocal()

    try:
        total_incidents = db.query(Incident).count()

        open_incidents = db.query(Incident).filter(
            Incident.status == "open"
        ).count()

        resolved_incidents = db.query(Incident).filter(
            Incident.status == "resolved"
        ).count()

        return {
            "total_incidents": total_incidents,
            "open_incidents": open_incidents,
            "resolved_incidents": resolved_incidents
        }

    finally:
        db.close()


@app.get("/incidents/severity-statistics")
def get_incident_severity_statistics():
    db = SessionLocal()

    try:
        critical_incidents = db.query(Incident).filter(
            Incident.severity == "critical"
        ).count()

        warning_incidents = db.query(Incident).filter(
            Incident.severity == "warning"
        ).count()

        normal_incidents = db.query(Incident).filter(
            Incident.severity == "normal"
        ).count()

        return {
            "critical_incidents": critical_incidents,
            "warning_incidents": warning_incidents,
            "normal_incidents": normal_incidents
        }

    finally:
        db.close()


# Dynamic incident ID route comes AFTER static incident routes.

@app.get("/incidents/{incident_id}")
def get_incident_by_id(incident_id: int):
    db = SessionLocal()

    try:
        incident = db.query(Incident).filter(
            Incident.id == incident_id
        ).first()

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found"
            )

        return {
            "id": incident.id,
            "api_id": incident.api_id,
            "severity": incident.severity,
            "message": incident.message,
            "status": incident.status,
            "failure_count": incident.failure_count,
            "created_at": incident.created_at,
            "updated_at": incident.updated_at
        }

    finally:
        db.close()


@app.patch("/incidents/{incident_id}/resolve")
def resolve_incident(incident_id: int):
    db = SessionLocal()

    try:
        incident = db.query(Incident).filter(
            Incident.id == incident_id
        ).first()

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found"
            )

        incident.status = "resolved"

        db.commit()
        db.refresh(incident)

        return {
            "message": "Incident resolved successfully",
            "incident_id": incident.id,
            "status": incident.status
        }

    finally:
        db.close()
