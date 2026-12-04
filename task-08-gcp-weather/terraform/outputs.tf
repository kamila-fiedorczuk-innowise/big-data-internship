output "data_bucket_name" {
  description = "Name of the bucket for weather data (bronze and silver layers)."
  value       = google_storage_bucket.data.name
}

output "source_bucket_name" {
  description = "Name of the bucket for Cloud Function source code."
  value       = google_storage_bucket.function_source.name
}

output "tomorrow_api_key_secret_id" {
  description = "ID of the secret holding the tomorrow.io API key."
  value       = google_secret_manager_secret.tomorrow_api_key.secret_id
}
