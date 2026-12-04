locals {
  data_bucket_name   = "${var.project_id}-weather-data"
  source_bucket_name = "${var.project_id}-function-source"
}

resource "google_storage_bucket" "data" {
  name     = local.data_bucket_name
  location = var.region

  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = var.force_destroy

  depends_on = [google_project_service.apis]
}

resource "google_storage_bucket" "function_source" {
  name     = local.source_bucket_name
  location = var.region

  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = var.force_destroy

  depends_on = [google_project_service.apis]
}
