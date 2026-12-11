from pyspark.sql import Window as W
from pyspark.sql import functions as F
from spark_utils import read_table


def top_children_actors(spark):
    actor_df = read_table(spark, "actor")
    film_actor_df = read_table(spark, "film_actor")
    film_category_df = read_table(spark, "film_category")
    category_df = read_table(spark, "category")

    children_cat_df = category_df.filter(F.col("name") == "Children")
    join_child_cat_df = children_cat_df.join(
        film_category_df, on="category_id", how="inner"
    )
    join_film_actor_df = join_child_cat_df.join(
        film_actor_df, on="film_id", how="inner"
    )
    join_actor_df = join_film_actor_df.join(actor_df, on="actor_id", how="inner")

    count_df = join_actor_df.groupBy("actor_id", "first_name", "last_name").agg(
        F.count("film_id").alias("film_count")
    )

    window_count = W.orderBy(F.col("film_count").desc())
    ranked_df = count_df.withColumn("rank", F.dense_rank().over(window_count))
    top_df = ranked_df.filter(F.col("rank") <= 3)

    result_df = top_df.orderBy(F.col("film_count").desc(), F.col("actor_id"))
    return result_df
