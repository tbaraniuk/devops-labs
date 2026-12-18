provider "docker" {
  host = var.docker_host
}

module "stack" {
  source = "../../modules/stack"

  env_name     = "integration"
  edge_network = "edge-net"

  image = var.image
  # the part after "@": a reference without a digest fails here, which is the point
  image_digest = split("@", var.image)[1]
  git_sha      = var.git_sha

  db_password  = var.db_password
  app_secret   = var.app_secret
  cat_greeting = var.cat_greeting
}
