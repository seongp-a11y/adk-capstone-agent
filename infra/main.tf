terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

variable "project_id" {
  type        = string
  description = "Synthetic GCP project ID for capstone deployment"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "Deployment region"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_secret_manager_secret" "api_key_ref" {
  secret_id = "capstone-agent-api-key"
  replication {
    auto {}
  }
}

output "secret_name" {
  value = google_secret_manager_secret.api_key_ref.secret_id
}
