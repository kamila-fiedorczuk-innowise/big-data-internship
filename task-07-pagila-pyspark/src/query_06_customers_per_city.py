from pyspark.sql import functions as F
from spark_utils import read_table


def customers_per_city(spark):
    customer_df = read_table(spark, "customer")
    city_df = read_table(spark, "city")
    address_df = read_table(spark, "address")

    join_address_df = customer_df.join(address_df, on="address_id", how="inner")
    join_city_df = join_address_df.join(city_df, on="city_id", how="inner")

    summary_df = join_city_df.groupBy("city_id", "city").agg(
        F.sum(F.when(F.col("active") == 1, 1).otherwise(0)).alias("active_customers"),
        F.sum(F.when(F.col("active") == 0, 1).otherwise(0)).alias("inactive_customers"),
    )
    result_df = summary_df.orderBy(F.col("inactive_customers").desc(), F.col("city"))
    return result_df
