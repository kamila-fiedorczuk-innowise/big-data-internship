from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(products_df, manufacturing_processes_df):
    unique_products_df = products_df.dropDuplicates()
    unique_manufacturing_processes_df = manufacturing_processes_df.dropDuplicates()
    join_df = unique_products_df.join(
        unique_manufacturing_processes_df, on="ProductID", how="inner"
    )
    return join_df
