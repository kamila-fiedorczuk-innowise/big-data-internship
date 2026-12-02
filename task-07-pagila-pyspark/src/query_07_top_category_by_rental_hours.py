from pyspark.sql import functions as F
from spark_utils import read_table


def rentals_with_details(spark):
    category_df = read_table(spark, "category")
    film_category_df = read_table(spark, "film_category")
    inventory_df = read_table(spark, "inventory")
    rental_df = read_table(spark, "rental")
    customer_df = read_table(spark, "customer")
    address_df = read_table(spark, "address")
    city_df = read_table(spark, "city")

    join_df = category_df.join(film_category_df, on="category_id", how="inner")
    join_inv_df = join_df.join(inventory_df, on="film_id", how="inner")
    join_rent_df = join_inv_df.join(rental_df, on="inventory_id", how="inner")
    join_cust_df = join_rent_df.join(customer_df, on="customer_id", how="inner")
    join_address_df = join_cust_df.join(address_df, on="address_id", how="inner")
    join_city_df = join_address_df.join(city_df, on="city_id", how="inner")

    rental_hours_df = join_city_df.withColumn(
        "rental_hours",
        (
            F.unix_timestamp(F.col("return_date"))
            - F.unix_timestamp(F.col("rental_date"))
        )
        / 3600,
    )
    return rental_hours_df


def top_category_for_cities(rental_df, city_condition):
    filter_df = rental_df.filter(city_condition)
    total_df = filter_df.groupBy("name").agg(
        F.round(F.sum("rental_hours"), 2).alias("total_hours")
    )
    result_df = total_df.orderBy(F.col("total_hours").desc()).limit(1)
    return result_df


def top_category_by_rental_hours(spark):
    rentals_df = rentals_with_details(spark).cache()
    a_cities_df = top_category_for_cities(
        rentals_df, F.lower(F.col("city")).startswith("a")
    )
    dash_cities_df = top_category_for_cities(rentals_df, F.col("city").contains("-"))

    a_labeled_df = a_cities_df.withColumn("city_group", F.lit("starts with 'a'"))
    dash_labeled_df = dash_cities_df.withColumn("city_group", F.lit("contains '-'"))

    result_df = a_labeled_df.unionByName(dash_labeled_df)
    return result_df
