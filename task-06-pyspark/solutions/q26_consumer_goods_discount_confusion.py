from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df):
    regex_df = df.withColumn(
        "dis_txt", F.regexp_extract(F.col("Description"), r"\[(\d+)% off\]", 1)
    )
    proc_df = regex_df.withColumn(
        "Discount",
        F.when(F.col("dis_txt") == "", 0).otherwise(
            F.col("dis_txt").cast("double") / 100
        ),
    )
    result_df = proc_df.drop("dis_txt")
    return result_df
