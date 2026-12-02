from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(companies, investments):
    join_df = companies.join(investments, on="company_id", how="inner")
    agg_df = join_df.groupBy("industry").agg(
        F.sum("amount").cast("double").alias("total_investment")
    )
    sorted_df = agg_df.orderBy(F.col("total_investment").desc())
    return sorted_df
