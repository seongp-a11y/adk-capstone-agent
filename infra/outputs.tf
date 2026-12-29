output "secret_manager_id" {
  value       = google_secret_manager_secret.api_key_ref.secret_id
  description = "Secret Manager resource ID injected at runtime"
}
