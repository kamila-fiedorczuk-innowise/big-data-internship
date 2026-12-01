from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(customers, orders, products):
    join_df = orders.join(customers, on="customer_id", how="left")
    full_join_df = join_df.join(products, on="product_id", how="left")

    name_df = full_join_df.withColumn(
        "first_name", F.split(F.col("full_name"), " ").getItem(0)
    )
    last_name_df = name_df.withColumn(
        "last_name", F.split(F.col("full_name"), " ").getItem(1)
    )
    prod_type_df = last_name_df.withColumn(
        "product_type", F.split(F.col("product_info"), ",").getItem(0)
    )
    prod_color_df = prod_type_df.withColumn(
        "product_color", F.split(F.col("product_info"), ",").getItem(1)
    )

    result_df = prod_color_df.select(
        "order_id",
        "customer_id",
        "first_name",
        "last_name",
        "location",
        "product_id",
        "product_type",
        "product_color",
        "quantity",
    )
    return result_df
