from pyspark.sql import functions as F
from spark_utils import read_table


def top_category_by_spending(spark):
    category_df = read_table(spark, "category")
    film_category_df = read_table(spark, "film_category")
    inventory_df = read_table(spark, "inventory")
    rental_df = read_table(spark, "rental")
    payment_df = read_table(spark, "payment")

    join_category_df = category_df.join(film_category_df, on="category_id", how="inner")
    join_inventory_df = join_category_df.join(inventory_df, on="film_id", how="inner")
    join_rental_df = join_inventory_df.join(rental_df, on="inventory_id", how="inner")
    join_payment_df = join_rental_df.join(payment_df, on="rental_id", how="inner")

    count_df = join_payment_df.groupBy("category_id", "name").agg(
        F.sum("amount").alias("money_spent")
    )
    result_df = (
        count_df.orderBy(F.col("money_spent").desc())
        .select("name", "money_spent")
        .limit(1)
    )
    return result_df
