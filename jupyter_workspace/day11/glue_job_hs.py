import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.sql import SparkSession
from pyspark.sql.functions import to_date, col

args = getResolvedOptions(sys.argv, ['JOB_NAME'])

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

spark.sparkContext.setLogLevel("ERROR")
print(spark.version)

GLUE_CATALOG_DATABASE = "demo_glue_catalog"
CLEANED_TABLE_NAME = "sales_tbl_cleaned"
AGGREGATED_TABLE_NAME = "sales_tbl_aggregated"

input_path = "s3://s3-heena-demo-session3/demo_data/5m-Sales-Records.csv"
cleaned_path = "s3://s3-heena-demo-session3/demo_data/cleaned/"
aggregated_path = "s3://s3-heena-demo-session3/demo_data/aggregated/"

sales_schema = """
Region string,
Country string,
Item_Type string,
Sales_Channel string,
Order_Priority string,
Order_Date string,
Order_ID Long,
Ship_Date string,
Units_Sold int,
Unit_Price double,
Unit_Cost double,
Total_Revenue double,
Total_Cost double,
Total_Profit double,
_corrupt_record string
"""

df = spark.read \
    .option("header", "true") \
    .option("mode", "PERMISSIVE") \
    .option("columnNameOfCorruptRecord", "_corrupt_record") \
    .schema(sales_schema) \
    .csv(input_path)

df = df.withColumn("Order_Date", to_date("Order_Date", "m/d/yyyy"))
df = df.withColumn("Ship_Date", to_date("Ship_Date", "m/d/yyyy"))

df.cache()
print(f"Total records: {df.count()}")

valid_df = df.filter("_corrupt_record IS NULL")
corrupt_df = df.filter("_corrupt_record IS NOT NULL")


valid_df.createOrReplaceTempView("salesdata")

valid_records = spark.sql("""
WITH sales_errors AS (
    SELECT *,
        CASE 
            WHEN Order_ID IS NULL THEN 'Order_ID is NULL'
            WHEN Country IS NULL THEN 'Country is NULL'
            WHEN Units_Sold IS NULL THEN 'Units_Sold is NULL'
            WHEN Units_Sold < 0 THEN 'Units_Sold is negative'
            WHEN Total_Revenue < 0 THEN 'Total_Revenue is negative'
            WHEN Total_Profit < 0 THEN 'Total_Profit is negative'
            WHEN Order_Date IS NULL THEN 'Order_Date is NULL'
            WHEN Ship_Date IS NULL THEN 'Ship_Date is NULL'
            WHEN Ship_Date < Order_Date THEN 'Ship_Date is earlier than Order_Date'
            ELSE NULL
        END AS error_flag
    FROM salesdata
)
SELECT *
FROM sales_errors
WHERE error_flag IS NULL
""")

print(f"Cleaned records: {valid_records.count()}")

valid_records.write.mode("overwrite").parquet(cleaned_path)
print(f"Written cleaned data to {cleaned_path}")

spark.sql(f"CREATE DATABASE IF NOT EXISTS {GLUE_CATALOG_DATABASE}")

valid_records.write \
    .mode("overwrite") \
    .option("path", cleaned_path) \
    .saveAsTable(f"{GLUE_CATALOG_DATABASE}.{CLEANED_TABLE_NAME}")

print(f"Saved cleaned table: {GLUE_CATALOG_DATABASE}.{CLEANED_TABLE_NAME}")

valid_records.createOrReplaceTempView("valid_sales_data")

aggregated_df = spark.sql(f"""
SELECT 
    Country,
    SUM(Total_Revenue) AS Total_Revenue_By_Country,
    SUM(Total_Cost) AS Total_Cost_By_Country,
    SUM(Total_Profit) AS Total_Profit_By_Country,
    SUM(Units_Sold) AS Total_Units_Sold_By_Country
FROM valid_sales_data
GROUP BY Country
""")

aggregated_df.write.mode("overwrite").parquet(aggregated_path)
print(f"Written aggregated data to {aggregated_path}")

aggregated_df.write \
    .mode("overwrite") \
    .option("path", aggregated_path) \
    .saveAsTable(f"{GLUE_CATALOG_DATABASE}.{AGGREGATED_TABLE_NAME}")

print(f"Saved aggregated table: {GLUE_CATALOG_DATABASE}.{AGGREGATED_TABLE_NAME}")

job.commit()
