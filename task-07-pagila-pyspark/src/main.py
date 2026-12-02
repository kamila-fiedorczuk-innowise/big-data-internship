import os

from pyspark.sql import SparkSession


def create_spark_session():
    spark = SparkSession.builder.appName("pagila-pyspark").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def read_table(spark, table_name):
    jdbc_url = (
        f"jdbc:postgresql://{os.environ['POSTGRES_HOST']}:"
        f"{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
    )
    connection_properties = {
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
        "driver": "org.postgresql.Driver",
    }
    return spark.read.jdbc(
        url=jdbc_url, table=table_name, properties=connection_properties
    )


def main():
    spark = create_spark_session()
    film_df = read_table(spark, "film")
    print(f"Number of films: {film_df.count()}")
    spark.stop()


if __name__ == "__main__":
    main()
