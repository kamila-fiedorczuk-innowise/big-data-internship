from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(MortgageDetails, UserMortgages):
    join_df = MortgageDetails.join(UserMortgages, on="MortgageID", how="inner")
    result_df = join_df.groupBy("MortgageType").agg(
        (F.sum(F.col("InterestRate")) / F.count(F.col("UserID"))).alias(
            "RateOfMortgage"
        )
    )
    return result_df
