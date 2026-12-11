resource "google_service_account" "weather_function" {
  account_id   = "weather-function"
  display_name = "Weather function runtime"
  description  = "Runtime identity for the Cloud Function: reads the API key from Secret Manager and writes raw JSON to the data bucket."

  depends_on = [google_project_service.apis]
}

resource "google_service_account" "weather_function_build" {
  account_id   = "weather-function-build"
  display_name = "Weather function build"
  description  = "Identity used by Cloud Build to build and deploy the Cloud Function."

  depends_on = [google_project_service.apis]
}

resource "google_service_account" "weather_scheduler" {
  account_id   = "weather-scheduler"
  display_name = "Weather scheduler"
  description  = "Identity used by Cloud Scheduler to invoke the Cloud Function every 10 minutes."

  depends_on = [google_project_service.apis]
}

resource "google_service_account" "weather_airflow" {
  account_id   = "weather-airflow"
  display_name = "Weather Airflow"
  description  = "Identity for local Airflow: reads bronze, writes silver, loads data into BigQuery."

  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_iam_member" "function_secret_accessor" {
  secret_id = google_secret_manager_secret.tomorrow_api_key.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.weather_function.email}"
}

resource "google_storage_bucket_iam_member" "function_data_writer" {
  bucket = google_storage_bucket.data.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.weather_function.email}"
}

resource "google_project_iam_member" "function_builder" {
  project = var.project_id
  role    = "roles/cloudbuild.builds.builder"
  member  = "serviceAccount:${google_service_account.weather_function_build.email}"
}

resource "google_storage_bucket_iam_member" "airflow_data_reader" {
  bucket = google_storage_bucket.data.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.weather_airflow.email}"
}

resource "google_storage_bucket_iam_member" "airflow_data_writer" {
  bucket = google_storage_bucket.data.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.weather_airflow.email}"
}

resource "google_project_iam_member" "airflow_bigquery" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.weather_airflow.email}"
}

resource "google_service_account_iam_member" "developer_impersonates_airflow" {
  service_account_id = google_service_account.weather_airflow.name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "user:${var.developer_email}"
}

resource "google_cloud_run_v2_service_iam_member" "scheduler_invokes_function" {
  name     = google_cloudfunctions2_function.fetch_weather.service_config[0].service
  location = var.region
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.weather_scheduler.email}"
}

resource "google_bigquery_dataset_iam_member" "airflow_weather_editor" {
  dataset_id = google_bigquery_dataset.weather_gold.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.weather_airflow.email}"
}
