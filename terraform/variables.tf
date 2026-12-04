# ─────────────────────────────────────────────────────────────
#  Input variables
# ─────────────────────────────────────────────────────────────

variable "docker_host" {
  description = "Docker daemon socket URL"
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "project_root" {
  description = "Absolute path to the project root (where docker/Dockerfile lives)"
  type        = string
  default     = ".."
}

variable "image_name" {
  description = "Name for the Docker image"
  type        = string
  default     = "deepvision-mlops"
}

variable "image_tag" {
  description = "Tag for the Docker image"
  type        = string
  default     = "latest"
}

variable "container_name" {
  description = "Name for the running container"
  type        = string
  default     = "deepvision-mlops"
}

variable "host_port" {
  description = "Host port to map to container port 8000"
  type        = number
  default     = 8000
}

variable "network_name" {
  description = "Docker network name"
  type        = string
  default     = "mlops-net"
}

variable "jenkins_url" {
  description = "Jenkins server URL reachable from container"
  type        = string
  default     = "http://host.docker.internal:8080"
}

variable "jenkins_user" {
  description = "Jenkins username"
  type        = string
  default     = "Akshaya"
}

variable "jenkins_api_token" {
  description = "Jenkins API token (pass via TF_VAR_jenkins_api_token or -var)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "jenkins_job_name" {
  description = "Jenkins pipeline job name"
  type        = string
  default     = "DeepVision-MLOps-Pipeline"
}

