from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(observations, species):
    join_df = species.join(observations, on="species_id", how="inner")
    window_count = W.orderBy(F.col("count").desc())
    result_df = join_df.withColumn("rank", F.rank().over(window_count)).filter(
        F.col("rank") <= 3
    )

    final_df = result_df.select(
        "obs_id", "species_id", "species_name", "location_id", "count"
    )
    return final_df
