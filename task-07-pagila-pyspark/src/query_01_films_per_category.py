from pyspark.sql import functions as F
from spark_utils import read_table


def films_per_category(spark):
    category_df = read_table(spark, "category")
    film_category_df = read_table(spark, "film_category")
    join_df = film_category_df.join(category_df, on="category_id", how="inner")
    count_df = join_df.groupBy("name").agg(F.count("film_id").alias("film_count"))
    result_df = count_df.orderBy(F.col("film_count").desc(), F.col("name"))
    return result_df
