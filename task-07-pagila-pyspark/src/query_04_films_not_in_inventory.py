from spark_utils import read_table


def films_not_in_inventory(spark):
    film_df = read_table(spark, "film")
    inventory_df = read_table(spark, "inventory")

    missing_films_df = film_df.join(inventory_df, on="film_id", how="left_anti")
    result_df = missing_films_df.select("title").orderBy("title")
    return result_df
