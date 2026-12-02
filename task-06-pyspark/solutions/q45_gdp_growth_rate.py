from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df1, df2):
    all_df = df1.unionByName(df2)
    window = W.partitionBy("Country").orderBy("Year")
    prev_df = all_df.withColumn("prev_GDP", F.lag(F.col("GDP")).over(window))
    grow_rate_df = prev_df.withColumn(
        "GDP_growth_rate",
        F.round((F.col("GDP") - F.col("prev_GDP")) / F.col("prev_GDP") * 100, 2),
    )
    result_df = grow_rate_df.select("Country", "Year", "GDP_growth_rate").orderBy(
        "Country", "Year"
    )
    return result_df
