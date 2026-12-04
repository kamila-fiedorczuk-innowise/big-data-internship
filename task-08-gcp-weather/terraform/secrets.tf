resource "google_secret_manager_secret" "tomorrow_api_key" {
  secret_id = "tomorrow-api-key"

  replication {
    auto {}
  }

  depends_on = [google_project_service.apis]
}
