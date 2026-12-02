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
