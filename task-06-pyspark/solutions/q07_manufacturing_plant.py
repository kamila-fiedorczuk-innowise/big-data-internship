from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(products, sales):
    revenue_sales_df = sales.groupBy("product_id").agg(
        F.sum("revenue").cast("int").alias("revenue")
    )
    join_df = revenue_sales_df.join(products, on="product_id", how="inner")
    window_rev = W.partitionBy("category").orderBy(F.col("revenue").desc())
    ranked_df = join_df.withColumn("rank", F.dense_rank().over(window_rev))
    top_df = ranked_df.filter(F.col("rank") <= 3)
    result_df = top_df.select("category", "product_name", "revenue", "rank")
    return result_df
