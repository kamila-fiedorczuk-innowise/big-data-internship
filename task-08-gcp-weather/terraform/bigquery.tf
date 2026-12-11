resource "google_bigquery_dataset" "weather_gold" {
  dataset_id                 = "weather_gold"
  location                   = var.region
  description                = "Gold layer: validated and deduplicated weather data ready for analysis."
  delete_contents_on_destroy = false

  depends_on = [google_project_service.apis]
}

resource "google_bigquery_table" "realtime_weather" {
  dataset_id          = google_bigquery_dataset.weather_gold.dataset_id
  table_id            = "realtime_weather"
  description         = "One row per realtime weather measurement per location."
  deletion_protection = true

  time_partitioning {
    type  = "DAY"
    field = "event_time"
  }

  schema = jsonencode([
    { name = "source_object", type = "STRING", mode = "REQUIRED", description = "GCS path of the bronze JSON file the row came from." },
    { name = "event_time", type = "TIMESTAMP", mode = "REQUIRED", description = "Measurement time from the data.time field (UTC)." },
    { name = "location_name", type = "STRING", mode = "REQUIRED", description = "Location name returned by the API." },
    { name = "location_lat", type = "FLOAT", mode = "NULLABLE", description = "Location latitude." },
    { name = "location_lon", type = "FLOAT", mode = "NULLABLE", description = "Location longitude." },
    { name = "location_type", type = "STRING", mode = "NULLABLE", description = "Location type returned by the API, e.g. administrative." },
    { name = "ingested_at_utc", type = "TIMESTAMP", mode = "REQUIRED", description = "Time when the row was processed by Airflow (UTC)." },
    { name = "weather_temperature", type = "FLOAT", mode = "NULLABLE", description = "Air temperature in degrees Celsius." },
    { name = "weather_humidity", type = "FLOAT", mode = "NULLABLE", description = "Relative humidity in percent (0-100)." },
    { name = "weather_windSpeed", type = "FLOAT", mode = "NULLABLE", description = "Wind speed in meters per second." },
    { name = "weather_cloudCover", type = "FLOAT", mode = "NULLABLE", description = "Cloud cover in percent (0-100)." },
    { name = "weather_precipitationProbability", type = "FLOAT", mode = "NULLABLE", description = "Probability of precipitation in percent (0-100)." },
  ])
}
