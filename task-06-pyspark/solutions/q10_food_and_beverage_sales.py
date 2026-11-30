from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(products, sales, inventory):
    sum_sales_df = sales.groupBy("product_id").agg(
        F.sum("quantity").cast("int").alias("total_quantity"),
        F.sum("revenue").cast("int").alias("total_revenue"),
    )
    sum_inventory_df = inventory.groupBy("product_id").agg(
        F.sum("stock").cast("int").alias("total_stock")
    )
    join_df = products.join(sum_sales_df, on="product_id", how="left")
    join_all_df = join_df.join(sum_inventory_df, on="product_id", how="left")
    no_nan_df = join_all_df.fillna(
        0, subset=["total_quantity", "total_revenue", "total_stock"]
    )
    result_df = no_nan_df.select(
        "product_id",
        "name",
        "category",
        "total_quantity",
        "total_revenue",
        "total_stock",
    )
    return result_df
