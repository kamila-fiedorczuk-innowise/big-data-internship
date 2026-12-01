from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(budget_df, spending_df):
    budget_agg_df = budget_df.groupBy("Department").agg(
        F.variance("Budget").cast("int").alias("Budget_Variance")
    )
    spending_agg_df = spending_df.groupBy("Department").agg(
        F.variance("Spending").cast("int").alias("Spending_Variance")
    )
    join_df = budget_agg_df.join(spending_agg_df, on="Department", how="inner")
    result_df = join_df.select("Department", "Budget_Variance", "Spending_Variance")
    return result_df
