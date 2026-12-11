from pyspark.sql import functions as F
from spark_utils import read_table


def top_actors_by_rentals(spark):
    actor_df = read_table(spark, "actor")
    film_actor_df = read_table(spark, "film_actor")
    inventory_df = read_table(spark, "inventory")
    rental_df = read_table(spark, "rental")

    join_actor_df = actor_df.join(film_actor_df, on="actor_id", how="inner")
    join_inventory_df = join_actor_df.join(inventory_df, on="film_id", how="inner")
    join_rental_df = join_inventory_df.join(rental_df, on="inventory_id", how="inner")

    count_df = join_rental_df.groupBy("actor_id", "first_name", "last_name").agg(
        F.count("rental_id").alias("rental_count")
    )
    result_df = count_df.orderBy(F.col("rental_count").desc(), F.col("actor_id")).limit(
        10
    )

    return result_df
