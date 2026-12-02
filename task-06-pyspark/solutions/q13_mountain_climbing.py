from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(mountain_info, mountain_climbers):
    window_cl = W.partitionBy("mountain_name").orderBy(F.col("climb_date").desc())
    num_df = mountain_climbers.withColumn("rn", F.row_number().over(window_cl))
    last_climb_df = num_df.filter(F.col("rn") == 1)
    result_df = last_climb_df.select(
        "mountain_name", "climber_name", "climb_date", "climb_time"
    )
    return result_df
