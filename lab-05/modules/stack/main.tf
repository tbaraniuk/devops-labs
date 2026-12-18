resource "docker_network" "network" {
  name = "${var.env_name}-network"
}

resource "docker_volume" "volume" {
  name = "${var.env_name}-volume"
}

resource "docker_image" "db" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_container" "db_container" {
  name  = "${var.env_name}-db"
  image = docker_image.db.image_id

  networks_advanced {
    name = docker_network.network.name
  }

  volumes {
    volume_name    = docker_volume.volume.name
    container_path = "/var/lib/postgresql/data"
  }

  env = [
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_DB=catshop",
  ]
}

resource "docker_image" "app" {
  name         = var.image
  keep_locally = true
}

resource "docker_container" "app_container" {
  count = var.replicas
  name  = "${var.env_name}-app-${count.index}"
  image = docker_image.app.image_id

  networks_advanced {
    name = docker_network.network.name
  }

  env = [
    "APP_ENV=${var.env_name}",
    "CAT_GREETING=${var.cat_greeting}",
    "APP_SECRET=${var.app_secret}",
    "GIT_SHA=${var.git_sha}",
    "IMAGE_DIGEST=${var.image_digest}",
    "INSTANCE_ID=${var.env_name}-app-${count.index}",
    "DATABASE_URL=postgresql://postgres:${var.db_password}@${docker_container.db_container.name}:5432/catshop",
  ]
}

resource "docker_image" "proxy" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "proxy" {
  name  = "${var.env_name}-proxy"
  image = docker_image.proxy.image_id

  networks_advanced {
    name = docker_network.network.name
  }

  networks_advanced {
    name = var.edge_network
  }

  upload {
    file = "/etc/nginx/conf.d/default.conf"
    content = templatefile("${path.module}/proxy.conf.tftpl", {
      app_names = docker_container.app_container[*].name
    })
  }
}
