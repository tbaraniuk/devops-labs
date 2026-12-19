output "url" {
  value = trimsuffix(coalesce(var.public_url, "http://${var.bind_ip}:${var.port}"), "/")
}
