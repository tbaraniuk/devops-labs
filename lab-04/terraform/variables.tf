variable "name" {
  type    = string
  default = "app"
}

variable "docker_host" {
  type = string
}

variable "port" {
  type = number
}

variable "bind_ip" {
  type = string
}

variable "replicas" {
  type    = number
  default = 2
}

variable "public_url" {
  type    = string
  default = ""
}
