# Task 07 - Pagila in PySpark

## Task description

Seven queries on the Pagila demo database (PostgreSQL), written with the
PySpark DataFrame API, without SQL:

1. Number of movies in each category, sorted in descending order.
2. Top 10 actors whose movies were rented the most, sorted in descending order.
3. Movie category with the highest total spending.
4. Titles of movies that are not in the inventory.
5. Top 3 actors with the most movies in the "Children" category (ties included).
6. Cities with the number of active and inactive customers, sorted by
   inactive customers in descending order.
7. Movie category with the highest total rental hours in cities starting
   with "a", and the same for cities containing "-".

Pagila and Spark run locally in Docker.

## Setup

1. Download the Pagila v3.1.0 files into `data/` and the PostgreSQL JDBC
   driver into `jars/` (both folders are ignored by git):

   ```
   Invoke-WebRequest -Uri "https://raw.githubusercontent.com/devrimgunduz/pagila/pagila-v3.1.0/pagila-schema.sql" -OutFile "data\pagila-schema.sql"
   Invoke-WebRequest -Uri "https://raw.githubusercontent.com/devrimgunduz/pagila/pagila-v3.1.0/pagila-data.sql" -OutFile "data\pagila-data.sql"
   Invoke-WebRequest -Uri "https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.4/postgresql-42.7.4.jar" -OutFile "jars\postgresql-42.7.4.jar"
   ```

2. Copy `.env.example` to `.env` and set your own password.
3. Start PostgreSQL (Pagila is loaded automatically on the first start):
   `docker compose up -d`
4. Run the PySpark code: `docker compose run --rm spark`

The local venv (`requirements.txt`) is only for code completion in the IDE.
The code runs in the Spark container.
