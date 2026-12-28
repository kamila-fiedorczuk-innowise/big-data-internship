# Big Data Internship

Tasks completed during the Big Data internship.

## Tasks

| Task | Description | Stack |
|---|---|---|
| [Task 01 - Python](task-01-python/) | Loads students and rooms from JSON into PostgreSQL, runs analytical SQL queries and exports the results to JSON | Python, PostgreSQL |
| [Task 02 - NumPy](task-02-numpy/) | NumPy exercises: array operations, plain Python vs vectorized NumPy implementations, and statistical analysis of cereal calorie data | Python, NumPy |
| [Task 03 - Pandas](task-03-pandas/) | Pandas exercises: analysis of 1994 US Census income data with filtering, grouping and aggregation | Python, pandas |
| [Task 04 - SQL](task-04-sql/) | SQL queries against the Pagila demo database: aggregations, joins, rankings with ties and filtering by city | PostgreSQL, SQL |
| [Task 05 - Airflow](task-05-airflow/) | Two Airflow DAGs: a file sensor, branching and a TaskGroup that cleans the data, then data-aware scheduling loads the result into MongoDB | Python, Airflow, pandas, MongoDB, Docker |
| [Task 06 - PySpark](task-06-pyspark/) | ZillaCode data engineering problems solved in PySpark (DataFrame API, window functions, joins) | Python, PySpark, Docker |
| [Task 07 - Pagila in PySpark](task-07-pagila-pyspark/) | Seven Pagila queries in the PySpark DataFrame API (joins, aggregations, window functions), reading PostgreSQL over JDBC | Python, PySpark, PostgreSQL, Docker |
| [Task 08 - GCP Weather Pipeline](task-08-gcp-weather/) | Weather data pipeline on GCP: a scheduled Cloud Function saves raw API responses to GCS, then an Airflow DAG validates and deduplicates them and loads the result into BigQuery | Python, Terraform, GCP, BigQuery, Airflow, Docker |
| [Task 09 - Databricks](task-09-databricks/) | Lakehouse pipeline with bronze, silver and gold layers: batch and streaming ingestion, Delta Lake features and a declarative pipeline (DLT) | Python, PySpark, SQL, Databricks, Delta Lake |

Each task folder has its own README.
