from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(transactions):
    window_client = W.partitionBy("customer_id").orderBy(F.col("date"))
    prev_df = transactions.withColumn(
        "previous_product", F.lag(F.col("product_id")).over(window_client)
    )
    no_na_df = prev_df.fillna("None", subset=["previous_product"])
    date_and_prod_df = no_na_df.withColumn(
        "date_and_product", F.concat_ws(" ", F.col("date"), F.col("previous_product"))
    )
    return date_and_prod_df
