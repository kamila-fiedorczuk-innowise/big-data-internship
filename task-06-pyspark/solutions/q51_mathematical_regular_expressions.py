from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df_math_expr):
    valid_df = df_math_expr.filter(F.col("expression").rlike(r"^\d+([+*/-]\d+)+$"))
    return valid_df
