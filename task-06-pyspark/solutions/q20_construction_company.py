from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("run-pyspark-code").getOrCreate()


def etl(projects, employees, equipment):
    emp_df = employees.groupBy("project_id").agg(
        F.count("employee_id").cast("int").alias("total_employees"),
        F.countDistinct("role").cast("int").alias("unique_roles"),
    )
    eqp_df = equipment.groupBy("project_id").agg(
        F.sum("cost").cast("int").alias("total_equipment_cost")
    )
    proj_duration_df = projects.withColumn(
        "duration_days", F.datediff(F.col("end_date"), F.col("start_date"))
    )
    join_df = proj_duration_df.join(emp_df, on="project_id", how="left")
    join_all_df = join_df.join(eqp_df, on="project_id", how="left")
    result_df = join_all_df.select(
        "project_id",
        "project_name",
        "start_date",
        "end_date",
        "duration_days",
        "total_employees",
        "unique_roles",
        "total_equipment_cost",
    )
    return result_df
