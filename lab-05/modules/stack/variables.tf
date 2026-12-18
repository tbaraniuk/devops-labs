variable "env_name" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "image" {
  type = string
}

variable "image_digest" {
  type = string
}

variable "git_sha" {
  type = string
}

variable "app_secret" {
  type      = string
  sensitive = true
}

variable "cat_greeting" {
  type = string
}

variable "edge_network" {
  type = string
}

variable "replicas" {
  type    = number
  default = 2
}
