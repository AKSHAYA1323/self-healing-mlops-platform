from fastapi import APIRouter
from backend.services.self_healing import self_healing_engine

router = APIRouter(prefix="/api/self-healing", tags=["Self-Healing Automation"])

@router.get("/status")
def get_self_healing_status():
    """Retrieve current self-healing status, recent incidents, and service health."""
    return self_healing_engine.get_status()

@router.post("/simulate-failure")
def simulate_failure():
    """Simulate service failure (stops container / triggers Nagios alert) for demo."""
    return self_healing_engine.simulate_failure()

@router.post("/recover")
def trigger_recovery():
    """Trigger automated recovery sequence (runs Ansible playbook / restarts container)."""
    return self_healing_engine.execute_recovery()

@router.get("/history")
def get_recovery_history():
    """Retrieve recent incidents timeline and self-healing log entries."""
    status = self_healing_engine.get_status()
    return {
        "recent_incidents": status.get("recent_incidents", []),
        "alerts_logs": status.get("alerts_logs", []),
        "last_recovery": status.get("last_recovery")
    }
