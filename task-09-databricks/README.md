# Task 09: Databricks Lakehouse Pipeline

Data pipeline on Databricks built with the medallion architecture (bronze, silver, gold).
It processes taxi trips, a small users file and mock drivers
generated with Faker. The same logic is implemented twice: as notebooks and as a
declarative pipeline (DLT). The project is deployed with a Databricks Asset Bundle.

## Architecture

```mermaid
flowchart LR
    files[Files in Unity Catalog Volume]
    files --> bronze[bronze]
    bronze --> silver[silver]
    silver --> gold[gold]
    files --> dlt[DLT pipeline: bronze, silver, gold]
    gold --> report[JSON report]
    dlt --> report
```

- **raw_files**: Volume with source files, streaming checkpoints and reports
- **bronze**: data loaded as-is
- **silver**: filtered and deduplicated data
- **gold**: aggregates and trips joined with driver profiles
- **dlt_pipeline**: all tables created by the DLT version

## Project structure

| Path | Purpose |
|---|---|
| `notebooks/00_config` | Shared names and paths |
| `notebooks/01_setup` | Schemas, Volume and folders |
| `notebooks/02_bronze_batch` | Batch ingestion of Parquet and Avro files |
| `notebooks/03_bronze_streaming` | Faker stream, checkpointing, schema evolution, Time Travel, RESTORE |
| `notebooks/04_silver` | Data cleansing |
| `notebooks/05_gold` | Aggregates, Liquid Clustering, Z-Order, OPTIMIZE, enriched trips |
| `notebooks/06_compare_dlt` | Comparison of the notebook and DLT results |
| `notebooks/07_governance` | GRANT and REVOKE for the `innowise` group |
| `notebooks/08_report` | JSON report with row counts and statuses |
| `dlt/dlt_pipeline` | DLT version with data quality expectations |
| `databricks.yml` | Asset Bundle: pipeline and job definition |
| `screenshots` | Pipeline, job and permission screenshots |
| `workflow_report.json` | Generated JSON report |

## How to run

1. Run `01_setup`.
2. Upload the `.parquet` file to `/Volumes/workspace/raw_files/landing/taxi`
   and the `.avro` file to `/Volumes/workspace/raw_files/landing/users`.
3. Run `03_bronze_streaming` once to create `bronze.drivers`.
4. Deploy the bundle and run the job:

```
databricks bundle validate --profile <profile>
databricks bundle deploy --profile <profile>
databricks bundle run medallion_job --profile <profile>
```

`07_governance` requires a user and an account group named `innowise`,
created in **Settings > Identity and access**.

## Results

| Table | Notebooks | DLT |
|---|---|---|
| Bronze trips | 2,964,624 | 2,964,624 |
| Silver trips | 2,723,805 | 2,723,805 |
| Bronze drivers | 1,040 | 1,060 |
| Silver drivers | 849 | 864 |
| Gold taxi metrics | 672 | 672 |
| Gold enriched trips | 2,723,805 | 2,723,805 |

- Expectations dropped 240,819 trips and 196 drivers.
- Silver trips are identical in both versions, checked row by row in `06_compare_dlt`.
- Driver counts differ because DLT reads all source files, including the batch
  with the `phone` column that was rolled back with RESTORE in the notebook version.

## Decisions and assumptions

- **Streaming trigger**: serverless compute does not support continuously running
  streams in notebooks, so the stream uses `availableNow` and is started again
  after each new batch of files.
- **Driver ID**: the required driver schema has no ID, so `car_number` is used
  for deduplication.
- **Registration date**: the users file has no such column, so the processing date is used.
- **Synthetic `driver_id`**: drivers are assigned to trips randomly. The join shows
  the technique only and must not be used for conclusions about drivers.
- **DLT syntax**: the `dlt` module is used as requested in the task. The product is now
  called Lakeflow pipelines and the recommended import is
  `from pyspark import pipelines as dp`.
- **OPTIMIZE**: the gold tables fit in single files, so the command had nothing to compact.
- **Job scope**: `03_bronze_streaming` is not part of the job. It generates new data and
  restores the table to a fixed version, so it is a one-time demonstration.

## Evidence

DLT pipeline:

![DLT pipeline graph](screenshots/dlt_pipeline_graph.png)

Job deployed with the bundle:

![Bundle job run](screenshots/dab_job_run.png)

Governance: [group members](screenshots/group_members.png),
[grants before REVOKE](screenshots/grants_before_revoke.png),
[grants after REVOKE](screenshots/grants_after_revoke.png)

Report: [workflow_report.json](workflow_report.json)
