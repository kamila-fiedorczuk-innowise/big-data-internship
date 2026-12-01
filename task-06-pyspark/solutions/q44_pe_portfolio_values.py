from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(portfolio, prices):
    join_df = portfolio.join(prices, on="company", how="inner")
    value_df = join_df.withColumn("value", F.col("shares") * F.col("closing_price"))
    sum_df = value_df.groupBy("PE_firm", "date").agg(
        F.sum("value").cast("int").alias("portfolio_value")
    )
    return sum_df
