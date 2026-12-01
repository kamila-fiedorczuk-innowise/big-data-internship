from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df1, df2):
    join_df = df1.join(df2, on="equipment_id", how="inner")

    window_cost = W.partitionBy("equipment_id").orderBy(
        F.col("maintenance_cost").desc()
    )
    ranked_cost_df = join_df.withColumn(
        "maintenance_cost_rank", F.dense_rank().over(window_cost)
    )

    window_date = W.partitionBy("equipment_id").orderBy(
        F.col("maintenance_date").desc()
    )
    num_date_df = ranked_cost_df.withColumn("rn", F.row_number().over(window_date))
    recent_df = num_date_df.filter(F.col("rn") == 1)

    result_df = recent_df.select(
        "equipment_id",
        "equipment_name",
        "purchase_date",
        F.col("maintenance_date").alias("latest_maintenance_date"),
        "maintenance_cost_rank",
    )
    return result_df
