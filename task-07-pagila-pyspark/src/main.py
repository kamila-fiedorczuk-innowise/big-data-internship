from query_01_films_per_category import films_per_category
from query_02_top_actors_by_rentals import top_actors_by_rentals
from query_03_top_category_by_spending import top_category_by_spending
from query_04_films_not_in_inventory import films_not_in_inventory
from query_05_top_children_actors import top_children_actors
from query_06_customers_per_city import customers_per_city
from query_07_top_category_by_rental_hours import top_category_by_rental_hours
from spark_utils import create_spark_session


def main():
    spark = create_spark_session()

    print("Query 1: number of films in each category")
    films_per_category(spark).show()
    print("Query 2: top 10 actors by number of rentals")
    top_actors_by_rentals(spark).show()
    print("Query 3: category with the highest total spending")
    top_category_by_spending(spark).show()
    print("Query 4: films that are not in the inventory")
    films_not_in_inventory(spark).show(50)
    print("Query 5: top 3 actors in Children films (ties included)")
    top_children_actors(spark).show()
    print("Query 6: active and inactive customers per city")
    customers_per_city(spark).show()
    print("Query 7: top category by rental hours for two groups of cities")
    top_category_by_rental_hours(spark).show()

    spark.stop()


if __name__ == "__main__":
    main()
