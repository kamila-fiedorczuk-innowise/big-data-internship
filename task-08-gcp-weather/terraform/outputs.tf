output "data_bucket_name" {
  description = "Name of the bucket for weather data (bronze and silver layers)."
  value       = google_storage_bucket.data.name
}

output "source_bucket_name" {
  description = "Name of the bucket for Cloud Function source code."
  value       = google_storage_bucket.function_source.name
}
