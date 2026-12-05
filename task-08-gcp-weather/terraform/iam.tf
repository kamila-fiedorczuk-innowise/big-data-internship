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
