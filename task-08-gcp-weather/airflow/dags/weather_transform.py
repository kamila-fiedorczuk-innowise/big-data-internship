"""Pure transformation logic for the weather silver pipeline (no Airflow imports)."""

import csv
import io
import logging

logger = logging.getLogger(__name__)

GOLD_SCHEMA = [
    {"name": "source_object", "type": "STRING", "mode": "REQUIRED"},
    {"name": "event_time", "type": "TIMESTAMP", "mode": "REQUIRED"},
    {"name": "location_name", "type": "STRING", "mode": "REQUIRED"},
    {"name": "location_lat", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "location_lon", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "location_type", "type": "STRING", "mode": "NULLABLE"},
    {"name": "ingested_at_utc", "type": "TIMESTAMP", "mode": "REQUIRED"},
    {"name": "weather_temperature", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "weather_humidity", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "weather_windSpeed", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "weather_cloudCover", "type": "FLOAT", "mode": "NULLABLE"},
    {"name": "weather_precipitationProbability", "type": "FLOAT", "mode": "NULLABLE"},
]

SILVER_COLUMNS = [field["name"] for field in GOLD_SCHEMA]

NUMERIC_RANGES = {
    "temperature": (-90, 70),
    "humidity": (0, 100),
    "windSpeed": (0, 150),
    "cloudCover": (0, 100),
    "precipitationProbability": (0, 100),
}


def flatten_record(payload: dict, source_object: str, ingested_at_utc: str) -> dict:
    """Flatten one API response into a single row with SILVER_COLUMNS keys."""
    data = payload.get("data", {})
    location = payload.get("location", {})
    values = data.get("values", {})
    row = {
        "source_object": source_object,
        "event_time": data.get("time"),
        "location_name": location.get("name"),
        "location_lat": location.get("lat"),
        "location_lon": location.get("lon"),
        "location_type": location.get("type"),
        "ingested_at_utc": ingested_at_utc,
        "weather_temperature": values.get("temperature"),
        "weather_humidity": values.get("humidity"),
        "weather_windSpeed": values.get("windSpeed"),
        "weather_cloudCover": values.get("cloudCover"),
        "weather_precipitationProbability": values.get("precipitationProbability"),
    }
    return row


def validate_record(payload: dict) -> list[str]:
    """Return a list of validation errors for one API response (empty list = valid)."""
    if not isinstance(payload, dict):
        return ["payload is not a JSON object"]

    errors = []

    data = payload.get("data")
    location = payload.get("location")

    if not isinstance(data, dict):
        errors.append("data is missing or not a dict")
    elif not isinstance(data.get("values"), dict):
        errors.append("data.values is missing or not a dict")
    if not isinstance(location, dict):
        errors.append("location is missing or not a dict")
    if errors:
        return errors

    if data.get("time") is None:
        errors.append("data.time is missing")
    if location.get("name") is None:
        errors.append("location.name is missing")

    values = data["values"]
    for field, (low, high) in NUMERIC_RANGES.items():
        value = values.get(field)
        if value is None:
            continue
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(f"{field} is not numeric: {value}")
            continue
        if not low <= value <= high:
            errors.append(f"{field} out of range: {value}")

    return errors


def deduplicate(rows: list[dict]) -> list[dict]:
    """Remove duplicate rows by (location_name, event_time), keeping the first one."""
    seen = set()
    unique_rows = []
    for row in rows:
        key = (row["location_name"], row["event_time"])
        if key in seen:
            continue
        seen.add(key)
        unique_rows.append(row)
    return unique_rows


def rows_to_csv(rows: list[dict]) -> str:
    """Serialize weather rows to CSV text with a header, in SILVER_COLUMNS order."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=SILVER_COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()
