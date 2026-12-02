from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(df_transactions, df_clients):
    clients_filter_df = df_clients.filter(F.col("ClientID") > 0)
    clients_no_dup_df = clients_filter_df.dropDuplicates(["ClientID"])
    trans_filter_df = df_transactions.filter(F.col("TransactionID") > 0)
    trans_no_dup_df = trans_filter_df.dropDuplicates(["TransactionID"])
    trans_final_df = trans_no_dup_df.filter(F.col("Date").rlike(r"^\d{4}-\d{2}-\d{2}$"))

    join_df = clients_no_dup_df.join(trans_final_df, on="ClientID", how="inner")
    amount_int_df = join_df.withColumn("Amount", F.col("Amount").cast("int"))
    result_df = amount_int_df.select(
        "TransactionID", "ClientID", "Date", "Amount", "ClientName", "Industry"
    )
    return result_df
