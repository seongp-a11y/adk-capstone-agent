terraform {
  required_version = ">= 1.5.0"
}

module "adk_capstone_infra" {
  source = "./infra"
}
