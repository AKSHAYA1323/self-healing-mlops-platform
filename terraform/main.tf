# ─────────────────────────────────────────────────────────────
#  Terraform – Docker provider for local/VM infrastructure
# ─────────────────────────────────────────────────────────────

terraform {
  required_version = ">= 1.3.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# ── Provider ──────────────────────────────────────────────────
provider "docker" {
  host = var.docker_host
}

# ── Docker Network ───────────────────────────────────────────
resource "docker_network" "mlops_net" {
  name   = var.network_name
  driver = "bridge"
}

# ── Docker Image (uses locally built deepvision-mlops image) ───
resource "docker_image" "mlops_api" {
  name         = "${var.image_name}:${var.image_tag}"
  keep_locally = true
}

# ── Docker Volume for model weights ──────────────────────────
resource "docker_volume" "model_weights" {
  name = "mlops_model_weights"
}

# ── Docker Container ─────────────────────────────────────────
resource "docker_container" "mlops_api" {
  name  = var.container_name
  image = docker_image.mlops_api.image_id

  ports {
    internal = 8000
    external = var.host_port
  }

  networks_advanced {
    name = docker_network.mlops_net.id
  }

  volumes {
    volume_name    = docker_volume.model_weights.name
    container_path = "/app/models"
  }

  volumes {
    host_path      = "/var/run/docker.sock"
    container_path = "/var/run/docker.sock"
  }

  volumes {
    host_path      = "${var.project_root}/terraform"
    container_path = "/app/terraform"
    read_only      = true
  }

  volumes {
    host_path      = "${var.project_root}/ansible"
    container_path = "/app/ansible"
    read_only      = true
  }

  restart = "unless-stopped"

  env = [
    "PYTHONUNBUFFERED=1",
    "JENKINS_URL=${var.jenkins_url}",
    "JENKINS_USER=${var.jenkins_user}",
    "JENKINS_API_TOKEN=${var.jenkins_api_token}",
    "JENKINS_JOB_NAME=${var.jenkins_job_name}",
    "DOCKER_CONTAINER_NAME=${var.container_name}"
  ]

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
    interval     = "30s"
    timeout      = "5s"
    start_period = "15s"
    retries      = 3
  }

  # Wait for the container to be healthy before marking as created
  must_run = true
}

