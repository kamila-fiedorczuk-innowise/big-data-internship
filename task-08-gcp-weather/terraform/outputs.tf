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

output "weather_function_sa_email" {
  description = "Email of the Cloud Function runtime service account."
  value       = google_service_account.weather_function.email
}

output "weather_function_build_sa_email" {
  description = "Email of the Cloud Function build service account."
  value       = google_service_account.weather_function_build.email
}

output "weather_scheduler_sa_email" {
  description = "Email of the Cloud Scheduler service account."
  value       = google_service_account.weather_scheduler.email
}

output "weather_airflow_sa_email" {
  description = "Email of the Airflow service account."
  value       = google_service_account.weather_airflow.email
}

output "function_url" {
  description = "HTTPS URL of the weather ingestion Cloud Function."
  value       = google_cloudfunctions2_function.fetch_weather.service_config[0].uri
}

output "gold_table_id" {
  description = "Full ID of the gold BigQuery table (project.dataset.table)."
  value       = "${var.project_id}.${google_bigquery_dataset.weather_gold.dataset_id}.${google_bigquery_table.realtime_weather.table_id}"
}
