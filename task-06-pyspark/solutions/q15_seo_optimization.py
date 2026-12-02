from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(pages):
    window_domain = W.partitionBy("domain")
    best_df = pages.withColumn(
        "highest_seo_score", F.max("seo_score").over(window_domain)
    )
    best_rows_df = best_df.filter(F.col("highest_seo_score") == F.col("seo_score"))
    window_all = W.partitionBy()
    with_best_df = best_rows_df.withColumn(
        "overall_max", F.max("seo_score").over(window_all)
    )
    is_best = F.col("overall_max") == F.col("seo_score")
    page_df = with_best_df.withColumn(
        "overall_highest_page", F.when(is_best, F.col("url"))
    )
    mark_df = page_df.withColumn(
        "overall_highest_score", F.when(is_best, F.col("seo_score"))
    )
    result_df = mark_df.select(
        "domain",
        F.col("url").alias("highest_seo_page"),
        "highest_seo_score",
        "overall_highest_page",
        "overall_highest_score",
    )
    return result_df
