from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(customers, orders, products):
    join_df = customers.join(orders, on="customer_id", how="inner")
    join_all_df = join_df.join(products, on="product_id", how="inner")
    full_df = join_all_df.withColumn(
        "customer_name", F.concat_ws(" ", F.col("first_name"), F.col("last_name"))
    )
    result_df = full_df.select(
        "order_id",
        "customer_name",
        "email",
        "product_name",
        "category",
        "order_date",
    )
    return result_df
