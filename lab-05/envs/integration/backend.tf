terraform {
  backend "http" {
    # address, lock_address and unlock_address come from `terraform init -backend-config`
    # the course backend speaks POST and DELETE, not the default LOCK and UNLOCK
    lock_method    = "POST"
    unlock_method  = "DELETE"
    retry_wait_min = 5
  }
}
