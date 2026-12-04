from fastapi import APIRouter
from backend.services.monitoring import monitoring_service

router = APIRouter(prefix="/api/monitoring", tags=["Monitoring & Nagios"])

@router.get("/status")
def get_monitoring_status():
    """Retrieve Nagios host and service checks status."""
    return monitoring_service.get_monitoring_overview()

@router.get("/alerts")
def get_active_alerts():
    """Retrieve active Nagios monitoring alerts."""
    overview = monitoring_service.get_monitoring_overview()
    return {
        "active_alerts": overview.get("active_alerts", []),
        "critical_count": overview.get("critical_services", 0)
    }

@router.get("/metrics")
def get_system_metrics():
    """Retrieve real-time host system utilization metrics."""
    return monitoring_service.get_system_metrics()
