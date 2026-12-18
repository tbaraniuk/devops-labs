variable "docker_host" {
  type = string
}

variable "port" {
  type = number
}

variable "bind_ip" {
  type = string
}

variable "environments" {
  type    = list(string)
  default = ["integration", "prod"]
}
