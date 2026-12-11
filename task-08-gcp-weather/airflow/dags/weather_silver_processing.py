"""Process one hour of bronze weather JSON into a silver CSV and load it into the BigQuery gold table."""

import json
import logging
import os
from datetime import UTC, datetime, timedelta

from airflow.providers.google.cloud.hooks.gcs import GCSHook
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import (
    GCSToBigQueryOperator,
)
from airflow.sdk import Param, dag, task
from weather_transform import (
    GOLD_SCHEMA,
    deduplicate,
    flatten_record,
    rows_to_csv,
    validate_record,
)

logger = logging.getLogger(__name__)

GCS_DATA_BUCKET = os.environ["GCS_DATA_BUCKET"]
BQ_GOLD_TABLE = os.environ["BQ_GOLD_TABLE"]
WEATHER_LOCATION = os.environ["WEATHER_LOCATION"]
AIRFLOW_SA_EMAIL = os.environ["AIRFLOW_SA_EMAIL"]


@dag(
    dag_id="weather_silver_processing",
    schedule=None,
    start_date=datetime(2026, 12, 1, tzinfo=UTC),
    catchup=False,
    params={
        "source_path": Param(
            None,
            type=["null", "string"],
            description="Optional GCS prefix to process, e.g. bronze/weather/realtime/warsaw/2026/12/07/09/. "
            "If empty, the previous UTC hour is processed.",
        ),
    },
    tags=["weather", "gcp"],
)
def weather_silver_processing():
    @task
    def get_source_prefix(params: dict | None = None) -> str:
        """Return the bronze prefix to process: source_path param or the previous UTC hour."""
        source_path = (params or {}).get("source_path")
        if source_path:
            prefix = source_path if source_path.endswith("/") else f"{source_path}/"
        else:
            previous_hour = datetime.now(UTC) - timedelta(hours=1)
            prefix = f"bronze/weather/realtime/{WEATHER_LOCATION}/{previous_hour:%Y/%m/%d/%H}/"
        logger.info("Processing prefix: %s", prefix)
        return prefix

    @task
    def list_source_files(prefix: str) -> list[str]:
        """List JSON files under the prefix; fail if there are none."""
        hook = GCSHook(impersonation_chain=AIRFLOW_SA_EMAIL)
        files = [
            name
            for name in hook.list(GCS_DATA_BUCKET, prefix=prefix)
            if name.endswith(".json")
        ]
        if not files:
            raise ValueError(f"No .json files found in gs://{GCS_DATA_BUCKET}/{prefix}")
        logger.info("Found %d JSON files.", len(files))
        return files

    @task
    def transform_to_silver(prefix: str, files: list[str]) -> str:
        """Validate, flatten and deduplicate records, then write a single CSV to the silver layer."""
        hook = GCSHook(impersonation_chain=AIRFLOW_SA_EMAIL)
        processed_at = datetime.now(UTC)
        ingested_at_utc = processed_at.isoformat()

        rows = []
        for file in files:
            raw = hook.download(bucket_name=GCS_DATA_BUCKET, object_name=file)
            try:
                record = json.loads(raw)
            except json.JSONDecodeError:
                logger.warning("Skipping %s: invalid JSON.", file)
                continue
            errors = validate_record(record)
            if errors:
                logger.warning("Skipping %s: %s", file, "; ".join(errors))
                continue
            rows.append(
                flatten_record(
                    record, f"gs://{GCS_DATA_BUCKET}/{file}", ingested_at_utc
                )
            )

        unique_rows = deduplicate(rows)
        logger.info(
            "Files: %d, valid rows: %d, after deduplication: %d.",
            len(files),
            len(rows),
            len(unique_rows),
        )
        if not unique_rows:
            raise ValueError(
                "No valid records left after validation and deduplication."
            )

        csv_text = rows_to_csv(unique_rows)
        silver_prefix = prefix.replace("bronze/", "silver/", 1)
        silver_object = f"{silver_prefix}{processed_at:%Y%m%dT%H%M%SZ}.csv"
        hook.upload(
            bucket_name=GCS_DATA_BUCKET,
            object_name=silver_object,
            data=csv_text,
            mime_type="text/csv",
        )
        logger.info("Saved gs://%s/%s", GCS_DATA_BUCKET, silver_object)
        return silver_object

    prefix = get_source_prefix()
    files = list_source_files(prefix)
    silver_object = transform_to_silver(prefix, files)

    GCSToBigQueryOperator(
        task_id="load_to_bigquery",
        bucket=GCS_DATA_BUCKET,
        source_objects=[silver_object],
        destination_project_dataset_table=BQ_GOLD_TABLE,
        source_format="CSV",
        skip_leading_rows=1,
        write_disposition="WRITE_APPEND",
        create_disposition="CREATE_NEVER",
        schema_fields=GOLD_SCHEMA,
        autodetect=False,
        impersonation_chain=AIRFLOW_SA_EMAIL,
    )


weather_silver_processing()
