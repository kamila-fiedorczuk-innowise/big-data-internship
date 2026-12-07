"""Cloud Function: fetch realtime weather from tomorrow.io and store raw JSON in GCS (bronze)."""

import logging
import os
from datetime import UTC, datetime

import functions_framework
import requests
from google.cloud import secretmanager, storage

TOMORROW_REALTIME_URL = "https://api.tomorrow.io/v4/weather/realtime"
REQUEST_TIMEOUT_SECONDS = 10

logging.basicConfig(level=logging.INFO, force=True)
logger = logging.getLogger(__name__)


def get_api_key(project_id: str, secret_id: str) -> str:
    """Read the latest version of the API key from Secret Manager."""
    client = secretmanager.SecretManagerServiceClient()
    secret_version_name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": secret_version_name})
    api_key = response.payload.data.decode("utf-8")
    logger.info("API key retrieved from Secret Manager.")
    return api_key


def fetch_realtime_weather(api_key: str, location: str) -> str:
    """Call the tomorrow.io realtime endpoint and return the raw response body."""
    response = requests.get(
        TOMORROW_REALTIME_URL,
        params={"location": location},
        headers={"apikey": api_key},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.text


def build_object_path(location: str, now: datetime) -> str:
    """Build the bronze object path: bronze/weather/realtime/<location>/YYYY/MM/DD/HH/<timestamp>.json."""
    hour_folder = now.strftime("%Y/%m/%d/%H")
    file_stamp = now.strftime("%Y%m%dT%H%M%SZ")
    return f"bronze/weather/realtime/{location}/{hour_folder}/{file_stamp}.json"


def save_to_gcs(bucket_name: str, object_path: str, content: str) -> None:
    """Upload content as a JSON object to GCS."""
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(object_path)
    blob.upload_from_string(content, content_type="application/json")
    logger.info("Saved gs://%s/%s", bucket_name, object_path)


@functions_framework.http
def fetch_weather(request):
    """HTTP entry point called by Cloud Scheduler."""
    project_id = os.environ["GCP_PROJECT_ID"]
    secret_id = os.environ["SECRET_ID"]
    bucket_name = os.environ["DATA_BUCKET"]
    location = os.environ["WEATHER_LOCATION"]

    now = datetime.now(UTC)

    api_key = get_api_key(project_id, secret_id)
    raw_body = fetch_realtime_weather(api_key, location)
    object_path = build_object_path(location, now)
    save_to_gcs(bucket_name, object_path, raw_body)

    return f"Saved {object_path}", 200
