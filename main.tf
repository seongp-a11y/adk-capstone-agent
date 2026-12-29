terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

variable "project_id" {
  type        = string
  description = "GCP project ID for ADK Capstone Agent"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "Deployment region for Cloud Run / ADK"
}

resource "google_secret_manager_secret" "gemini_api_key" {
  secret_id = "adk-capstone-gemini-api-key"
  project   = var.project_id

  replication {
    auto {}
  }
}

module "adk_capstone_infra" {
  source = "./infra"
}

output "root_secret_id" {
  value       = google_secret_manager_secret.gemini_api_key.secret_id
  description = "Secret Manager ID referenced by the agent runtime"
}
