# ─────────────────────────────────────────────────────────────
#  Outputs
# ─────────────────────────────────────────────────────────────

output "container_id" {
  description = "ID of the running MLOps API container"
  value       = docker_container.mlops_api.id
}

output "container_name" {
  description = "Name of the running container"
  value       = docker_container.mlops_api.name
}

output "image_id" {
  description = "ID of the built Docker image"
  value       = docker_image.mlops_api.image_id
}

output "api_url" {
  description = "URL where the FastAPI service is reachable"
  value       = "http://localhost:${var.host_port}"
}

output "health_url" {
  description = "Health check URL"
  value       = "http://localhost:${var.host_port}/health"
}

