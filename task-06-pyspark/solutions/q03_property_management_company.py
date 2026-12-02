from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(properties_df, landlords_df):
    unique_properties_df = properties_df.dropDuplicates()
    unique_landlords_df = landlords_df.dropDuplicates()
    total_df = unique_properties_df.groupBy("landlord_id").agg(
        F.sum("rent").cast("float").alias("total_rental_income")
    )
    join_df = total_df.join(unique_landlords_df, on="landlord_id", how="inner")
    full_name_df = join_df.withColumn(
        "landlord_name", F.concat_ws(" ", F.col("first_name"), F.col("last_name"))
    )
    result_df = full_name_df.select(
        "landlord_id", "landlord_name", "total_rental_income"
    ).orderBy("landlord_id")
    return result_df
