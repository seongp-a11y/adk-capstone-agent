variable "project_id" {
  type        = string
  description = "GCP project ID for ADK capstone deployment"
}

variable "region" {
  type        = string
  default     = "us-central1"
  description = "Cloud Run / ADK deployment region"
}
