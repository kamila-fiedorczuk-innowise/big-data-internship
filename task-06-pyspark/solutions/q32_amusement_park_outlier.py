from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(rides, visitors):
    avg_visitors_df = visitors.groupBy("ride_id").agg(
        F.avg("rating").alias("average_rating")
    )
    window_cl = W.partitionBy()
    avg_df = avg_visitors_df.withColumn(
        "overall_avg", F.avg("average_rating").over(window_cl)
    )

    too_low = F.col("average_rating") < F.col("overall_avg") * 0.5
    too_high = F.col("average_rating") > F.col("overall_avg") * 1.5
    is_anomalous_df = avg_df.withColumn("is_anomalous", too_low | too_high)
    clean_df = is_anomalous_df.drop("overall_avg")

    join_df = rides.join(clean_df, on="ride_id", how="inner")
    return join_df
