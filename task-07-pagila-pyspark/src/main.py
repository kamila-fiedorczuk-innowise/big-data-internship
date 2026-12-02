from query_01_films_per_category import films_per_category
from spark_utils import create_spark_session


def main():
    spark = create_spark_session()

    print("Query 1: number of films in each category")
    films_per_category(spark).show()

    spark.stop()


if __name__ == "__main__":
    main()
