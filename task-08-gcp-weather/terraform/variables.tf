variable "project_id" {
  type        = string
  description = "GCP project ID where all resources are created."

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id must be 6-30 chars: lowercase letters, digits and hyphens, start with a letter, not end with a hyphen."
  }
}

variable "region" {
  type        = string
  description = "GCP region for regional resources."
  default     = "us-central1"
}

variable "environment" {
  type        = string
  description = "Deployment environment, used in resource labels."
  default     = "dev"

  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "environment must be one of: dev, test, prod."
  }
}

variable "owner" {
  type        = string
  description = "Resource owner, used in resource labels."

  validation {
    condition     = can(regex("^[a-z0-9_-]{1,63}$", var.owner))
    error_message = "owner must be 1-63 chars: lowercase letters, digits, hyphens and underscores."
  }
}

variable "force_destroy" {
  type        = bool
  description = "Allow Terraform to delete non-empty buckets. Keep false to protect data."
  default     = false
}

variable "developer_email" {
  type        = string
  description = "Email of the developer who impersonates the Airflow service account."

  validation {
    condition     = can(regex("^[^@ ]+@[^@ ]+\\.[^@ ]+$", var.developer_email))
    error_message = "developer_email must look like name@domain.tld."
  }
}

variable "weather_location" {
  type        = string
  description = "City name passed to the weather API and used in the bronze object path."
  default     = "warsaw"

  validation {
    condition     = can(regex("^[a-z-]+$", var.weather_location))
    error_message = "weather_location must contain only lowercase letters and hyphens."
  }
}

variable "scheduler_paused" {
  type        = bool
  description = "Pause the Cloud Scheduler job. Set to false to call the function every 10 minutes."
  default     = true
}
