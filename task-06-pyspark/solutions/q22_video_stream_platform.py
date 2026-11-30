from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(user_behavior_df, subscription_df):
    user_to_date_df = user_behavior_df.withColumn(
        "date", F.to_date(F.col("date"), "yyyy-MM-dd")
    )
    sub_start_df = subscription_df.withColumn(
        "subscriptionStart", F.to_date(F.col("subscriptionStart"), "yyyy-MM-dd")
    )
    sub_to_date_df = sub_start_df.withColumn(
        "subscriptionEnd", F.to_date(F.col("subscriptionEnd"), "yyyy-MM-dd")
    )

    join_df = user_to_date_df.join(sub_to_date_df, on="userId", how="inner")

    after_start = F.col("date") >= F.col("subscriptionStart")
    before_end = (F.col("date") <= F.col("subscriptionEnd")) | F.col(
        "subscriptionEnd"
    ).isNull()
    valid_watch_df = join_df.filter(after_start & before_end)

    result_df = valid_watch_df.groupBy("userId").agg(
        F.sum("watchDuration").cast("int").alias("totalWatchTime")
    )
    return result_df
