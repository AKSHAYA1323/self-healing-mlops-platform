from fastapi import APIRouter
from backend.services.devops import devops_service

router = APIRouter(prefix="/api/devops", tags=["DevOps & MLOps"])


@router.get("/status")
def get_devops_status():
    """Retrieve live DevOps integration status (Jenkins, Docker, Terraform, Ansible, Nagios, MLflow)."""
    return devops_service.get_overview()


@router.get("/cicd")
def get_cicd_pipeline():
    """Retrieve live Jenkins CI/CD pipeline stage execution."""
    return devops_service.get_cicd_status()


@router.post("/ci-cd/trigger")
def trigger_cicd_pipeline():
    """Trigger a real build on the configured Jenkins pipeline."""
    return devops_service.trigger_cicd_build()


@router.get("/containers")
def get_docker_containers():
    """Retrieve live Docker container list and resource metrics."""
    return {
        "connection": devops_service.get_docker_connection(),
        "containers": devops_service.get_docker_containers()
    }


@router.get("/terraform")
def get_terraform_info():
    """Retrieve Terraform provisioned infrastructure status."""
    return devops_service.get_terraform_status()


@router.get("/ansible")
def get_ansible_info():
    """Retrieve Ansible configuration and playbook readiness."""
    return devops_service.get_ansible_status()
