from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(aerospace_df, company_df):
    join_df = aerospace_df.join(
        company_df, aerospace_df["company_id"] == company_df["id"], how="inner"
    )
    clean_df = join_df.select(
        aerospace_df["id"],
        aerospace_df["name"].alias("equipment_name"),
        aerospace_df["type"].alias("equipment_type"),
        aerospace_df["status"].alias("equipment_status"),
        company_df["name"].alias("company_name"),
        company_df["country"],
    )
    is_active = F.col("equipment_status") == "active"
    is_usa = F.col("country") == "USA"
    equipment_df = clean_df.withColumn(
        "status_label",
        F.when(is_active & is_usa, "Domestic Active")
        .when(is_active, "Foreign Active")
        .otherwise("Inactive"),
    )
    return equipment_df
