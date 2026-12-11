data "archive_file" "function_source" {
  type        = "zip"
  source_dir  = "${path.module}/../function"
  output_path = "${path.module}/.build/function-source.zip"
}

resource "google_storage_bucket_object" "function_source" {
  name   = "function-source-${data.archive_file.function_source.output_md5}.zip"
  bucket = google_storage_bucket.function_source.name
  source = data.archive_file.function_source.output_path
}

resource "google_cloudfunctions2_function" "fetch_weather" {
  name     = "fetch-weather"
  location = var.region

  build_config {
    runtime         = "python314"
    entry_point     = "fetch_weather"
    service_account = google_service_account.weather_function_build.id

    source {
      storage_source {
        bucket = google_storage_bucket.function_source.name
        object = google_storage_bucket_object.function_source.name
      }
    }
  }

  service_config {
    service_account_email = google_service_account.weather_function.email
    available_memory      = "256M"
    timeout_seconds       = 60
    max_instance_count    = 1
    ingress_settings      = "ALLOW_ALL"

    environment_variables = {
      GCP_PROJECT_ID   = var.project_id
      SECRET_ID        = google_secret_manager_secret.tomorrow_api_key.secret_id
      DATA_BUCKET      = google_storage_bucket.data.name
      WEATHER_LOCATION = var.weather_location
    }
  }

  depends_on = [google_project_iam_member.function_builder]
}

resource "google_cloud_scheduler_job" "fetch_weather_schedule" {
  name      = "fetch-weather-every-10-min"
  region    = var.region
  schedule  = "*/10 * * * *"
  time_zone = "Etc/UTC"
  paused    = var.scheduler_paused

  http_target {
    http_method = "POST"
    uri         = google_cloudfunctions2_function.fetch_weather.service_config[0].uri

    oidc_token {
      service_account_email = google_service_account.weather_scheduler.email
      audience              = google_cloudfunctions2_function.fetch_weather.service_config[0].uri
    }
  }

  depends_on = [google_cloud_run_v2_service_iam_member.scheduler_invokes_function]
}
