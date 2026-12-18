variable "docker_host" {
  type = string
}

# full reference with a digest: ghcr.io/<owner>/<repo>@sha256:...
variable "image" {
  type = string
}

variable "git_sha" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "app_secret" {
  type      = string
  sensitive = true
}

variable "cat_greeting" {
  type = string
}
