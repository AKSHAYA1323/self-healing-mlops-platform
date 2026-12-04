from fastapi import APIRouter, Query
from backend.services.logs_service import logs_service

router = APIRouter(prefix="/api/logs", tags=["Logs & Audits"])

@router.get("")
def get_logs(
    service: str = Query("all", description="Service filter: all, app, docker, ansible, nagios, self_heal, jenkins"),
    search: str = Query("", description="Search substring"),
    limit: int = Query(100, description="Max entries to return")
):
    """Retrieve aggregated searchable logs across all platform subsystems."""
    return {
        "service_filter": service,
        "search_term": search,
        "logs": logs_service.get_logs(service=service, search=search, limit=limit)
    }
