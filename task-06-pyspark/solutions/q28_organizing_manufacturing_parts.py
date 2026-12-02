from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df1, df2):
    join_df = df1.join(df2, on="product_id", how="inner")
    window_date = W.partitionBy().orderBy(F.col("manufacturing_date"))
    row_num_df = join_df.withColumn("row_number", F.row_number().over(window_date))
    return row_num_df
