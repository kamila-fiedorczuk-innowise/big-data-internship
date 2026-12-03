# Task 08: GCP Weather Data Pipeline

End-to-end data ingestion and transformation pipeline on Google Cloud Platform.

## Architecture

- **Ingestion:** Cloud Function (Gen2) triggered every 10 minutes by Cloud Scheduler,
  fetches realtime weather data from the tomorrow.io API and stores raw JSON in GCS (bronze layer).
- **Processing:** local Airflow DAG reads the previous hour of JSON files, flattens and validates
  records, and writes a CSV file to GCS (silver layer).
- **Serving:** the same data is loaded into a BigQuery table (gold layer).
- **Infrastructure:** provisioned with Terraform; API key stored in Secret Manager;
  separate service accounts per service with least-privilege IAM.
