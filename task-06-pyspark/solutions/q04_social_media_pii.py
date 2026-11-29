from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(input_df):
    domain_df = input_df.withColumn(
        "email_domain", F.split(F.col("email"), "@").getItem(1)
    )
    anon_tel_df = domain_df.withColumn(
        "anon_phone",
        F.concat(F.lit("******"), F.substring(F.col("phone").cast("string"), 7, 4)),
    )
    result_df = anon_tel_df.select("user_id", "email_domain", "anon_phone")
    return result_df
