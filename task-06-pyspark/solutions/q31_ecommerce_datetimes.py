from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df_orders, df_products):
    join_df = df_orders.join(df_products, on="product_id", how="inner")

    date_df = join_df.withColumn(
        "order_dt", F.to_date(F.col("order_date"), "MM/dd/yyyy")
    )
    day_num_df = date_df.withColumn("day_number", F.dayofweek(F.col("order_dt")))
    is_weekend_df = day_num_df.withColumn(
        "is_weekend", F.col("day_number").isin([1, 7])
    )

    result_df = is_weekend_df.select(
        "user_id", "product_name", "category", "order_date", "is_weekend"
    )
    return result_df
