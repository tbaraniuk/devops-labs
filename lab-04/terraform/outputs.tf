output "url" {
  value = coalesce(var.public_url, "http://${var.bind_ip}:${var.port}")
}
