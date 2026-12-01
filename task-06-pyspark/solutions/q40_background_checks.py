from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(background_checks):
    crime_df = background_checks.withColumn(
        "crime_count", F.size(F.split(F.col("criminal_record"), ","))
    )
    jobs_df = crime_df.withColumn(
        "jobs_count", F.size(F.split(F.col("employment_history"), ","))
    )
    degrees_df = jobs_df.withColumn(
        "degrees_count", F.size(F.split(F.col("education_history"), ","))
    )
    places_df = degrees_df.withColumn(
        "places_lived_count", F.size(F.split(F.col("address"), ","))
    )

    result_df = places_df.select(
        "check_id",
        "full_name",
        "dob",
        "crime_count",
        "jobs_count",
        "degrees_count",
        "places_lived_count",
    )
    return result_df
