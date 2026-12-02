from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df_accounts, df_activities, df_exit_surveys):
    unique_activities_df = df_activities.dropDuplicates(
        ["user_id", "activity_date", "activity_type"]
    )
    join_df = df_accounts.join(unique_activities_df, on="user_id", how="outer")
    join_all_df = join_df.join(df_exit_surveys, on="user_id", how="outer")
    sorted_df = join_all_df.orderBy(F.col("user_id"), F.col("activity_date").desc())
    return sorted_df
