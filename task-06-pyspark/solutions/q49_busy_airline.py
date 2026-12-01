from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(flights, airports, planes):
    origin_df = airports.select(
        F.col("airport_id").alias("origin_airport"),
        F.col("airport_name").alias("origin_name"),
    )
    destination_df = airports.select(
        F.col("airport_id").alias("destination_airport"),
        F.col("airport_name").alias("destination_name"),
    )

    step1_df = flights.join(origin_df, on="origin_airport", how="inner")
    step2_df = step1_df.join(destination_df, on="destination_airport", how="inner")
    step3_df = step2_df.join(
        planes, step2_df["flight_id"] == planes["plane_id"], how="inner"
    )

    result_df = step3_df.select(
        "flight_id",
        F.length(F.trim(F.col("origin_name"))).alias("origin_airport_name_length"),
        F.length(F.trim(F.col("destination_name"))).alias(
            "destination_airport_name_length"
        ),
        F.length(F.trim(F.col("plane_model"))).alias("plane_model_length"),
    )
    return result_df
