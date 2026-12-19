provider "docker" {
  host = var.docker_host
}

# The network every environment's proxy joins. Environments refer to it by
# this name, so it must match `edge_network` in envs/*.
resource "docker_network" "edge" {
  name = "edge-net"
}

resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "edge" {
  name  = "edge"
  image = docker_image.nginx.image_id

  networks_advanced {
    name = docker_network.edge.name
  }

  # The only published port in the whole lab.
  ports {
    internal = 80
    external = var.port
    ip       = var.bind_ip
  }

  upload {
    file    = "/etc/nginx/conf.d/default.conf"
    content = templatefile("${path.module}/nginx.conf.tftpl", { environments = var.environments })
  }
}
