from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Boolean
from datetime import datetime

from app.database import Base


class MonitoredAPI(Base):
    __tablename__ = "monitored_apis"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    status = Column(String, default="unknown")
    created_at = Column(DateTime, default=datetime.utcnow)
class MonitoringResult(Base):
    __tablename__ = "monitoring_results"

    id = Column(Integer, primary_key=True, index=True)

    api_id = Column(Integer, ForeignKey("monitored_apis.id"))

    status = Column(String, nullable=False)

    status_code = Column(Integer, nullable=True)

    response_time_ms = Column(Float, nullable=True)

    performance = Column(String, nullable=True)

    latency_spike = Column(Boolean, default=False)

    error_message = Column(String, nullable=True)

    checked_at = Column(DateTime, default=datetime.utcnow)

    anomaly_detected = Column(Boolean, default=False)

    anomaly_severity = Column(String, default="normal")

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)

    api_id = Column(
        Integer,
        ForeignKey("monitored_apis.id"),
        nullable=False
    )

    severity = Column(String, nullable=False)

    message = Column(String, nullable=False)

    status = Column(String, default="open")

    failure_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )