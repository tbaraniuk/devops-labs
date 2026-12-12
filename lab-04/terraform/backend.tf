terraform {
  backend "http" {
    address        = "https://grizik.tech/tfstate/tbaraniuk/lab-04"
    lock_address   = "https://grizik.tech/tfstate/tbaraniuk/lab-04/lock"
    unlock_address = "https://grizik.tech/tfstate/tbaraniuk/lab-04/lock"
    # the course backend speaks POST and DELETE, not the default LOCK and UNLOCK
    lock_method    = "POST"
    unlock_method  = "DELETE"
    retry_wait_min = 5
  }
}
