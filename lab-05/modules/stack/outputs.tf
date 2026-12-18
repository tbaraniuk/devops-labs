output "proxy_name" {
  description = "Name of this environment's proxy container, which edge routes to by name"
  value       = docker_container.proxy.name
}
