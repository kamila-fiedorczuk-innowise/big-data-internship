# Task 08: GCP Weather Data Pipeline

End-to-end data ingestion and transformation pipeline on Google Cloud Platform:
a Cloud Function collects realtime weather data every 10 minutes, a local Airflow DAG
validates and transforms one hour of data, and the result is stored as a CSV file (silver)
and loaded into BigQuery (gold). All cloud infrastructure is provisioned with Terraform.

## Architecture

```mermaid
flowchart LR
    S[Cloud Scheduler<br/>every 10 min] -->|OIDC token| F[Cloud Function Gen2<br/>fetch-weather]
    SM[Secret Manager<br/>tomorrow-api-key] --> F
    F -->|GET realtime| API[tomorrow.io API]
    F -->|raw JSON| B[(GCS bronze/)]
    B --> A[Local Airflow DAG<br/>weather_silver_processing]
    A -->|CSV| SV[(GCS silver/)]
    SV -->|GCSToBigQueryOperator| G[(BigQuery<br/>weather_gold.realtime_weather)]
```

| Layer | Storage | Content | Written by |
|---|---|---|---|
| Bronze | `gs://<project>-weather-data/bronze/weather/realtime/<location>/YYYY/MM/DD/HH/<timestamp>.json` | raw API response, unchanged | Cloud Function |
| Silver | `gs://<project>-weather-data/silver/weather/realtime/<location>/YYYY/MM/DD/HH/<run_ts>.csv` | validated, flattened, deduplicated records (one CSV per run) | Airflow DAG |
| Gold | BigQuery table `weather_gold.realtime_weather` | the same processed records, typed and partitioned by `event_time`, ready for SQL and reporting | Airflow DAG |

Silver and gold hold the same records, as required by the task. The difference is the purpose:
silver is a cheap file copy for reprocessing, gold is a typed warehouse table for queries and dashboards.

All timestamps and date-based paths use **UTC**.

## Repository structure

```
task-08-gcp-weather/
├── terraform/                 # infrastructure as code
│   ├── versions.tf            # pinned Terraform and provider versions
│   ├── providers.tf           # Google provider with default labels
│   ├── variables.tf           # validated input variables
│   ├── terraform.tfvars.example
│   ├── apis.tf                # required Google APIs
│   ├── storage.tf             # data bucket and function source bucket
│   ├── secrets.tf             # Secret Manager secret (container only)
│   ├── iam.tf                 # service accounts and least-privilege IAM
│   ├── function.tf            # Cloud Function Gen2 and Cloud Scheduler job
│   ├── bigquery.tf            # gold dataset and table
│   └── outputs.tf
├── function/                  # Cloud Function source code
│   ├── main.py
│   └── requirements.txt
├── airflow/                   # local Airflow (Docker Compose)
│   ├── docker-compose.yaml
│   ├── .env.example
│   └── dags/
│       ├── weather_silver_processing.py   # DAG
│       └── weather_transform.py           # pure validation/transformation logic
└── docs/evidence/             # screenshots of the end-to-end run
```

Terraform uses a flat layout with one file per topic. The project has a single environment and no
repeated sets of resources, so modules would add complexity without benefit.

## Infrastructure (Terraform)

Resources: 10 Google APIs, 2 GCS buckets, Secret Manager secret, 4 service accounts with IAM bindings,
Cloud Function Gen2 with its source archive, Cloud Scheduler job, BigQuery dataset and table.

Practices applied:
- **Pinned versions**: Terraform `~> 1.17`, providers `google ~> 8.0`, `archive ~> 2.0`; `.terraform.lock.hcl` is committed.
- **Validated variables**: project ID, owner label, environment, location and developer email are checked with `validation` blocks.
- **Labels**: `environment` and `owner` are added to every supported resource through `default_labels` in the provider.
- **Outputs**: bucket names, secret ID, service account emails, function URL and full gold table ID.
- **No hardcoded secrets**: Terraform creates only the secret container; the API key value is added with `gcloud`, so it never appears in `.tf` files or in Terraform state.
- **State-safe defaults**: `force_destroy = false` on buckets, `deletion_protection = true` on the BigQuery table, `delete_contents_on_destroy = false` on the dataset, `disable_on_destroy = false` on APIs, and only additive `*_iam_member` resources (no authoritative `*_iam_binding` / `*_iam_policy`).
- **Automatic redeploy**: the function source zip name contains its MD5 hash, so any code change creates a new object and triggers a redeploy.

## Security and IAM

Each service has its own service account. Roles are granted on the narrowest possible resource.

| Service account | Used by | Roles | Scope |
|---|---|---|---|
| `weather-function` | Cloud Function at runtime | `secretmanager.secretAccessor` | the `tomorrow-api-key` secret only |
| | | `storage.objectCreator` | data bucket only (create, no read/overwrite) |
| `weather-function-build` | Cloud Build during deployment | `cloudbuild.builds.builder` | project |
| `weather-scheduler` | Cloud Scheduler | `run.invoker` | the `fetch-weather` function only |
| `weather-airflow` | local Airflow | `storage.objectViewer`, `storage.objectCreator` | data bucket only |
| | | `bigquery.dataEditor` | `weather_gold` dataset only |
| | | `bigquery.jobUser` | project (this role exists only at project level) |
| developer (user) | local Airflow | `iam.serviceAccountTokenCreator` | `weather-airflow` service account only |

- **No service account keys.** The function runs as its own service account. Local Airflow uses the developer's Application Default Credentials mounted read-only into the containers and **impersonates** `weather-airflow` (`impersonation_chain`), so the DAG has only that account's permissions.
- **API key**: stored only in Secret Manager, read by the function at runtime and sent in the `apikey` HTTP header (not in the URL), so it does not appear in error messages or logs.
- **Function access**: ingress is open so Cloud Scheduler can reach the function, but invocation requires `run.invoker`; other callers get HTTP 403.
- **Buckets**: uniform bucket-level access and enforced public access prevention.
- Google automatically created the App Engine default and Compute Engine default service accounts when the APIs were enabled. The pipeline does not use them: every component runs on its dedicated account.

## Cloud Function

`function/main.py`, entry point `fetch_weather`, runtime `python314`.
On each call it reads the API key from Secret Manager, requests current weather for the configured
location from the tomorrow.io realtime endpoint and saves the response body unchanged to bronze.
Configuration comes from environment variables set by Terraform: `GCP_PROJECT_ID`, `SECRET_ID`,
`DATA_BUCKET`, `WEATHER_LOCATION`. The job runs every 10 minutes (`*/10 * * * *`, UTC); the
`scheduler_paused` variable turns it on and off.

## Airflow DAG: `weather_silver_processing`

- **Trigger mode**: manual (`schedule=None`), `catchup=False`, as required by the task.
  If a schedule is requested, it can be switched to hourly with `schedule="5 * * * *"` (minute 5 of every hour,
  so the last file of the previous hour, saved at :50, is already in bronze). This is not enabled.
- **Parameter** `source_path` (optional): a bronze prefix to process. If empty, the previous full UTC hour is processed.

| Task | What it does |
|---|---|
| `get_source_prefix` | returns `source_path` or the prefix of the previous UTC hour |
| `list_source_files` | lists `.json` files under the prefix; **fails if there are none** |
| `transform_to_silver` | downloads, validates, flattens and deduplicates records; writes one CSV to silver; **fails if no valid records remain** |
| `load_to_bigquery` | `GCSToBigQueryOperator` appends the CSV to the gold table (`WRITE_APPEND`, `CREATE_NEVER`) |

Tasks pass only small values through XCom (prefix, list of paths, CSV path), never the data itself.
The transformation logic lives in `weather_transform.py` as plain Python functions without Airflow
imports, so it can be tested locally.

**Validation rules** (invalid records are skipped with a warning log):
- `data`, `location` and `data.values` must exist and be objects;
- `temperature`, `humidity`, `windSpeed`, `cloudCover`, `precipitationProbability` must be numeric if present (booleans are rejected);
- ranges if present: humidity, cloudCover, precipitationProbability `0..100`; temperature `-90..70`; windSpeed `0..150`;
- additional rule: `data.time` and `location.name` must be present, because `event_time` and `location_name` are `REQUIRED` columns in the gold table and a missing value would make the whole BigQuery load fail;
- deduplication by `(location_name, event_time)`, keeping the first occurrence.

## How to run

Prerequisites: Google Cloud project with billing (Free Trial), `gcloud`, Terraform 1.17+, Docker Desktop,
and a tomorrow.io API key.

1. Log in:
```
   gcloud auth login
   gcloud auth application-default login
   gcloud config set project <project-id>
   gcloud auth application-default set-quota-project <project-id>
```
2. Infrastructure: copy `terraform/terraform.tfvars.example` to `terraform.tfvars`, fill in the values, then in `terraform/`:
```
   terraform init
   terraform apply
```
3. Add the API key to Secret Manager (PowerShell; the key is not saved in command history):
```
   $key = Read-Host "Paste API key"
   Set-Content -Path "$env:TEMP\tomorrow_key.txt" -Value $key -NoNewline
   gcloud secrets versions add tomorrow-api-key --data-file="$env:TEMP\tomorrow_key.txt"
   Remove-Item "$env:TEMP\tomorrow_key.txt"
```
4. Start ingestion: set `scheduler_paused = false` in `terraform.tfvars` and run `terraform apply`.
5. Airflow: copy `airflow/.env.example` to `airflow/.env`, fill in the values (Google Cloud values come from `terraform output`), then in `airflow/`:
```
   docker compose up airflow-init
   docker compose up -d
```
6. After at least one full hour of data, open http://localhost:8080, enable `weather_silver_processing` and trigger it.

## Evidence

**1. Bronze: one JSON file every 10 minutes** (folder `11` = 11:00–11:59 UTC; the console shows creation times in local time, UTC+1)
![Bronze files](docs/evidence/01_bronze_files.png)

**2. Cloud Scheduler job: every 10 minutes, last run successful**
![Scheduler job](docs/evidence/02_scheduler_job.png)

**3. Function invocations by Cloud Scheduler every 10 minutes, HTTP 200**
![Function logs](docs/evidence/03_function_logs.png)

**4. Successful DAG run** (`load_to_bigquery` shows try 2: see "Issues and decisions")
![DAG success](docs/evidence/04_dag_success.png)

**5. Transformation log: 6 files, 6 valid rows, 6 after deduplication, CSV saved to silver**
![Transform log](docs/evidence/05_dag_transform_log.png)

**6. Silver CSV: header with schema columns and 6 records**
![Silver CSV](docs/evidence/06_silver_csv.png)

**7. Gold table in BigQuery**
![BigQuery result](docs/evidence/07_bigquery_result.png)

**8. Separate service accounts, none with downloaded keys**
![Service accounts](docs/evidence/08_service_accounts.png)

**9. Validation rule: the DAG fails when no JSON files exist under the prefix** (`source_path` set to an empty folder; downstream tasks are `upstream_failed`)
![No files](docs/evidence/09_dag_no_files_fail.png)

## Issues and decisions

- **BigQuery load schema.** The first run of `load_to_bigquery` failed: `GCSToBigQueryOperator` requires
  an explicit schema when `autodetect=False`, even for an existing table. The schema is now defined once
  in `weather_transform.py` (`GOLD_SCHEMA`) and the CSV column order is derived from it. Autodetection
  was not used because it could infer different types (for example `INTEGER` for humidity instead of `FLOAT`).
  As a result, the gold schema is defined in two places (Terraform and Python) and both must be updated together.
- **Function logging.** INFO logs from the function were not visible in Cloud Logging, because the
  runtime configures logging before user code and `logging.basicConfig` was silently ignored.
  Fixed with `basicConfig(..., force=True)`.
- **Resources created automatically by Google**: the `gcf-v2-sources-<project-number>-<region>` bucket,
  the `gcf-artifacts` Artifact Registry repository and the default App Engine / Compute service accounts.
  They are not managed by Terraform, so `terraform destroy` does not remove them; deleting the project does.

## Limitations

- Deduplication works within one DAG run. Processing the same hour twice appends the same records to gold again.
  A production version would use `MERGE` on `(location_name, event_time)` or delete the hour before loading.
- One location is collected, to stay within the tomorrow.io free plan limits (25 requests per hour).

## Cost and cleanup

The project ran on the Google Cloud Free Trial, with a budget alert on actual (pre-credit) costs.
Cleanup after review:
1. `terraform destroy` (set `force_destroy = true` and remove `deletion_protection` from the table first, or skip this step and go to 2);
2. delete the Google Cloud project (removes all resources, including those created automatically by Google);
3. close the billing account and remove the payment method;
4. `gcloud auth application-default revoke`.
