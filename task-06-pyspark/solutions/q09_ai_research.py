from pyspark.sql import SparkSession
from pyspark.sql import Window as W
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(research_papers, authors):
    join_df = authors.join(research_papers, on="paper_id", how="inner")
    window_author = W.partitionBy("paper_id").orderBy(F.col("author_id"))
    ranked_df = join_df.withColumn("row_number", F.row_number().over(window_author))
    result_df = ranked_df.select("paper_id", "author_id", "name", "row_number")
    return result_df
