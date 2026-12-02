from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df_models, df_usage):
    total_uses_df = df_usage.groupBy("Model_ID").agg(
        F.sum("Uses").cast("int").alias("Total_Uses")
    )
    window_cl = W.partitionBy("Model_Type")
    avg_accuracy_df = df_models.withColumn(
        "Average_Accuracy", F.avg("Accuracy").over(window_cl)
    )
    join_df = total_uses_df.join(avg_accuracy_df, on="Model_ID", how="inner")
    result_df = join_df.select(
        "Model_ID",
        "Model_Name",
        "Model_Type",
        "Accuracy",
        "Total_Uses",
        "Average_Accuracy",
    )
    return result_df
