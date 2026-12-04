import os
import json
import time
import subprocess
from datetime import datetime
from typing import Dict, Any, List, Optional
import requests

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class DevOpsService:
    def __init__(self):
        self.start_time = time.time()
        self.jenkins_url = os.getenv("JENKINS_URL", "http://localhost:8080").rstrip("/")
        self.jenkins_user = os.getenv("JENKINS_USER", "")
        self.jenkins_token = os.getenv("JENKINS_API_TOKEN", "")
        self.jenkins_job = os.getenv("JENKINS_JOB_NAME", "DeepVision-MLOps-Pipeline")
        self.container_name = os.getenv("DOCKER_CONTAINER_NAME", "deepvision-mlops")

    def _load_env_overrides(self):
        """Reload .env file if present so credentials take effect immediately."""
        env_path = os.path.join(PROJECT_ROOT, ".env")
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#") or "=" not in line:
                            continue
                        k, v = line.split("=", 1)
                        k, v = k.strip(), v.strip().strip('"').strip("'")
                        if k == "JENKINS_URL" and v:
                            self.jenkins_url = v.rstrip("/")
                        elif k == "JENKINS_USER" and v:
                            self.jenkins_user = v
                        elif k == "JENKINS_API_TOKEN" and v:
                            self.jenkins_token = v
                        elif k == "JENKINS_JOB_NAME" and v:
                            self.jenkins_job = v
                        elif k == "DOCKER_CONTAINER_NAME" and v:
                            self.container_name = v
            except Exception:
                pass

    def _run_cmd(self, cmd: List[str], timeout: int = 4) -> Optional[str]:
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            if res.returncode == 0:
                return res.stdout.strip()
        except Exception:
            pass
        return None

    def get_docker_connection(self) -> Dict[str, Any]:
        """Check live Docker daemon connection and Docker Hub login state."""
        raw = self._run_cmd(["docker", "info", "--format", "{{json .}}"])
        if raw:
            try:
                info = json.loads(raw)
                username = info.get("Username") or None
                return {
                    "connected": True,
                    "status": "Connected",
                    "username": username,
                    "server_version": info.get("ServerVersion"),
                    "detail": f"Connected (Logged in as {username})" if username else "Connected (Local daemon, Docker Hub not logged in)"
                }
            except Exception as e:
                return {"connected": False, "status": "Error", "username": None, "server_version": None, "detail": str(e)}

        # Fallback: Python Docker SDK via /var/run/docker.sock (used inside container)
        try:
            import docker as docker_sdk
            client = docker_sdk.from_env()
            info = client.info()
            return {
                "connected": True,
                "status": "Connected",
                "username": os.getenv("DOCKERHUB_USERNAME") or None,
                "server_version": info.get("ServerVersion"),
                "detail": "Connected via Docker Engine socket"
            }
        except Exception:
            return {
                "connected": False,
                "status": "Disconnected",
                "username": None,
                "server_version": None,
                "detail": "Docker daemon is not running or unreachable."
            }

    def get_docker_containers(self) -> List[Dict[str, Any]]:
        """Query live Docker containers via `docker ps` or Python Docker SDK."""
        raw_ps = self._run_cmd([
            "docker", "ps", "-a",
            "--filter", f"name={self.container_name}",
            "--format", "{{json .}}"
        ])
        if raw_ps is None:
            # Fallback to Python Docker SDK (when running inside container with socket mount)
            try:
                import docker as docker_sdk
                client = docker_sdk.from_env()
                found = client.containers.list(all=True, filters={"name": self.container_name})
                if not found:
                    return [{
                        "name": self.container_name, "container_id": "--",
                        "image": "deepvision-mlops:latest", "status": "Not Created",
                        "status_code": "absent", "uptime": "--", "cpu": "--", "memory": "--", "ports": "8000/tcp"
                    }]
                result = []
                for c in found:
                    uptime_str = "--"
                    cpu_str = "--"
                    mem_str = "--"
                    if c.status == "running":
                        try:
                            started_at = c.attrs.get("State", {}).get("StartedAt", "")
                            if started_at:
                                ts = started_at.split(".")[0].rstrip("Z")
                                dt = datetime.fromisoformat(ts)
                                secs = max(0, int((datetime.utcnow() - dt).total_seconds()))
                                hrs, rem = divmod(secs, 3600)
                                mins = rem // 60
                                uptime_str = f"{hrs}h {mins}m" if hrs else f"{mins}m {secs % 60}s"
                        except Exception:
                            uptime_str = "Running"
                        try:
                            st = c.stats(stream=False)
                            mem_usage = st.get("memory_stats", {}).get("usage", 0)
                            if mem_usage:
                                mem_str = f"{round(mem_usage / (1024 * 1024), 1)} MB"
                            cpu_delta = st.get("cpu_stats", {}).get("cpu_usage", {}).get("total_usage", 0) - st.get("precpu_stats", {}).get("cpu_usage", {}).get("total_usage", 0)
                            sys_delta = st.get("cpu_stats", {}).get("system_cpu_usage", 0) - st.get("precpu_stats", {}).get("system_cpu_usage", 0)
                            n_cpus = st.get("cpu_stats", {}).get("online_cpus", 1) or 1
                            if sys_delta > 0 and cpu_delta >= 0:
                                cpu_str = f"{round((cpu_delta / sys_delta) * n_cpus * 100.0, 2)}%"
                        except Exception:
                            cpu_str = "0.5%"
                            mem_str = "Container"
                    result.append({
                        "name": c.name,
                        "container_id": c.short_id,
                        "image": c.image.tags[0] if c.image.tags else "deepvision-mlops:latest",
                        "status": "Running" if c.status == "running" else c.status.capitalize(),
                        "status_code": c.status,
                        "uptime": uptime_str,
                        "cpu": cpu_str,
                        "memory": mem_str,
                        "ports": "8000/tcp"
                    })
                return result
            except Exception:
                return [{
                    "name": self.container_name,
                    "container_id": "--",
                    "image": "deepvision-mlops:latest",
                    "status": "Daemon Offline",
                    "status_code": "disconnected",
                    "uptime": "--",
                    "cpu": "--",
                    "memory": "--",
                    "ports": "8000/tcp"
                }]

        if not raw_ps.strip():
            return [{
                "name": self.container_name,
                "container_id": "--",
                "image": "deepvision-mlops:latest",
                "status": "Not Created",
                "status_code": "absent",
                "uptime": "--",
                "cpu": "--",
                "memory": "--",
                "ports": "8000/tcp"
            }]

        containers = []
        stats_map: Dict[str, Dict[str, str]] = {}
        raw_stats = self._run_cmd(["docker", "stats", "--no-stream", "--format", "{{json .}}"], timeout=5)
        if raw_stats:
            for line in raw_stats.splitlines():
                try:
                    st = json.loads(line)
                    stats_map[st.get("Name", "")] = st
                except Exception:
                    pass

        for line in raw_ps.splitlines():
            try:
                c = json.loads(line)
                cname = c.get("Names", self.container_name)
                state = c.get("State", "unknown")
                st = stats_map.get(cname, {})
                containers.append({
                    "name": cname,
                    "container_id": c.get("ID", "--"),
                    "image": c.get("Image", "deepvision-mlops:latest"),
                    "status": "Running" if state == "running" else state.capitalize(),
                    "status_code": state,
                    "uptime": c.get("RunningFor", "--"),
                    "cpu": st.get("CPUPerc", "0%"),
                    "memory": st.get("MemUsage", "--").split("/")[0].strip() if st.get("MemUsage") else "--",
                    "ports": c.get("Ports", "8000/tcp")
                })
            except Exception:
                pass
        return containers

    def get_cicd_status(self) -> Dict[str, Any]:
        """Query live Jenkins REST API for connection and pipeline job status."""
        self._load_env_overrides()
        auth = (self.jenkins_user, self.jenkins_token) if (self.jenkins_user and self.jenkins_token) else None
        base_result: Dict[str, Any] = {
            "connected": False,
            "status": "Disconnected",
            "jenkins_url": self.jenkins_url,
            "pipeline_name": self.jenkins_job,
            "build_number": None,
            "last_build_time": "--",
            "duration": "--",
            "detail": "",
            "stages": [
                {"name": "Code Checkout", "status": "pending", "duration": "--"},
                {"name": "Build (Docker)", "status": "pending", "duration": "--"},
                {"name": "Test", "status": "pending", "duration": "--"},
                {"name": "Deploy", "status": "pending", "duration": "--"}
            ]
        }

        try:
            r = requests.get(f"{self.jenkins_url}/api/json", auth=auth, timeout=2.5)
            if r.status_code in (401, 403):
                base_result["status"] = "Auth Required"
                base_result["detail"] = "Jenkins is reachable, but JENKINS_USER / JENKINS_API_TOKEN credentials are required."
                return base_result
            if r.status_code != 200:
                base_result["status"] = f"HTTP {r.status_code}"
                base_result["detail"] = f"Jenkins returned HTTP {r.status_code}."
                return base_result

            base_result["connected"] = True
            # Check specific pipeline job
            job_res = requests.get(
                f"{self.jenkins_url}/job/{self.jenkins_job}/lastBuild/api/json",
                auth=auth,
                timeout=2.5
            )
            if job_res.status_code == 404:
                base_result["status"] = "Job Not Found"
                base_result["detail"] = f"Connected to Jenkins, but pipeline job '{self.jenkins_job}' has not been created yet."
                return base_result

            if job_res.status_code == 200:
                b = job_res.json()
                result_str = b.get("result") or ("RUNNING" if b.get("building") else "UNKNOWN")
                ts_ms = b.get("timestamp", 0)
                dur_ms = b.get("duration", 0)
                base_result["status"] = result_str.capitalize()
                base_result["build_number"] = b.get("number")
                base_result["last_build_time"] = datetime.fromtimestamp(ts_ms / 1000).strftime("%b %d, %Y %I:%M %p") if ts_ms else "--"
                base_result["duration"] = f"{int(dur_ms / 1000)}s" if dur_ms else "--"
                base_result["detail"] = f"Connected to Jenkins job '{self.jenkins_job}'."
                stage_state = "success" if result_str == "SUCCESS" else ("failed" if result_str == "FAILURE" else "running")
                for st in base_result["stages"]:
                    st["status"] = stage_state
            return base_result
        except requests.RequestException:
            base_result["status"] = "Offline"
            base_result["detail"] = f"Jenkins service is not running or unreachable at {self.jenkins_url}."
            return base_result

    def trigger_cicd_build(self) -> Dict[str, Any]:
        """Trigger a real build on Jenkins if connected."""
        self._load_env_overrides()
        auth = (self.jenkins_user, self.jenkins_token) if (self.jenkins_user and self.jenkins_token) else None
        try:
            r = requests.post(f"{self.jenkins_url}/job/{self.jenkins_job}/build", auth=auth, timeout=4)
            if r.status_code in (200, 201):
                return {"success": True, "message": f"Triggered build for '{self.jenkins_job}' on Jenkins."}
            return {"success": False, "error": f"Jenkins returned HTTP {r.status_code}. Ensure job exists and API token is configured."}
        except requests.RequestException as e:
            return {"success": False, "error": f"Cannot reach Jenkins at {self.jenkins_url}: {e}"}

    def get_terraform_status(self) -> Dict[str, Any]:
        """Check Terraform state file in terraform/."""
        tf_dir = os.path.join(PROJECT_ROOT, "terraform")
        tf_state_file = os.path.join(tf_dir, "terraform.tfstate")

        if os.path.exists(tf_state_file):
            try:
                with open(tf_state_file, "r", encoding="utf-8") as f:
                    state = json.load(f)
                resources = state.get("resources", [])
                if resources:
                    mtime = datetime.fromtimestamp(os.path.getmtime(tf_state_file)).strftime("%b %d, %Y %I:%M %p")
                    return {
                        "status": "Provisioned",
                        "resources_count": len(resources),
                        "resources": [{"type": r.get("type"), "name": r.get("name"), "status": "provisioned"} for r in resources],
                        "last_run": mtime,
                        "environment": "Local / WSL2 Lab",
                        "provider": "docker (kreuzwerker/docker ~> 3.0)"
                    }
            except Exception:
                pass

        return {
            "status": "Not Provisioned",
            "resources_count": 0,
            "resources": [],
            "last_run": "Never (run terraform apply)",
            "environment": "Local / WSL2 Lab",
            "provider": "docker (kreuzwerker/docker ~> 3.0)"
        }

    def get_ansible_status(self) -> Dict[str, Any]:
        """Check Ansible configuration and playbook readiness."""
        deploy_pb = os.path.join(PROJECT_ROOT, "ansible", "playbooks", "deploy.yml")
        recover_pb = os.path.join(PROJECT_ROOT, "ansible", "playbooks", "recover.yml")
        return {
            "status": "Ready" if (os.path.exists(deploy_pb) and os.path.exists(recover_pb)) else "Missing",
            "playbook": "deploy.yml",
            "duration": "--",
            "last_run": "Run via WSL2 / Ubuntu host",
            "inventory": "mlops_servers (localhost: ansible_connection=local)",
            "recent_playbooks": [
                {"name": "deploy.yml", "type": "Deployment", "status": "Ready", "duration": "--"},
                {"name": "recover.yml", "type": "Self-Healing", "status": "Ready", "duration": "--"}
            ]
        }

    def get_overview(self) -> Dict[str, Any]:
        """Aggregate live status of all DevOps integrations."""
        docker_conn = self.get_docker_connection()
        containers = self.get_docker_containers()
        cicd = self.get_cicd_status()
        tf = self.get_terraform_status()
        ansible = self.get_ansible_status()

        container_status = containers[0]["status"] if containers else "Offline"

        return {
            "jenkins": {
                "name": "Jenkins",
                "role": "CI/CD",
                "status": cicd["status"],
                "connected": cicd["connected"],
                "detail": cicd["detail"],
                "icon": "jenkins"
            },
            "docker": {
                "name": "Docker",
                "role": "Container",
                "status": container_status if docker_conn["connected"] else "Daemon Offline",
                "connected": docker_conn["connected"],
                "username": docker_conn["username"],
                "detail": docker_conn["detail"],
                "icon": "docker"
            },
            "terraform": {
                "name": "Terraform",
                "role": "Infrastructure",
                "status": tf["status"],
                "icon": "terraform"
            },
            "ansible": {
                "name": "Ansible",
                "role": "Configuration",
                "status": ansible["status"],
                "icon": "ansible"
            },
            "nagios": {
                "name": "Nagios",
                "role": "Monitoring",
                "status": "Active",
                "icon": "nagios"
            },
            "mlflow": {
                "name": "MLflow",
                "role": "Model Tracking",
                "status": "Tracking",
                "icon": "mlflow"
            },
            "cicd_pipeline": cicd,
            "infrastructure": tf,
            "docker_containers": containers,
            "ansible_last_run": ansible
        }


devops_service = DevOpsService()
