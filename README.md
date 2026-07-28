# Spark + Iceberg Development Environment

## Quick Start

```bash
docker compose up -d
```

- **Jupyter Lab**: http://localhost:8888 (no token required)
- **Opencode Web**: http://localhost:4096
- **Spark UI**: http://localhost:4040

## Running Spark in Jupyter

### 1. Start a Spark Session

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .master("local[*]") \
    .appName("MyApp") \
    .getOrCreate()
```

### 2. Read a CSV from S3

```python
df = spark.read.csv("s3://training-april-2026/data/customers.csv", header=True)
df.show()
df.createOrReplaceTempView("customers")
spark.sql("SELECT city, COUNT(*) AS cnt FROM customers GROUP BY city").show()
```

### 3. Read from MySQL (JDBC)

```python
df = spark.read.jdbc(
    url="jdbc:mysql://host:port/db",
    table="table_name",
    properties={"user": "user", "password": "pass", "driver": "com.mysql.cj.jdbc.Driver"}
)
```

### 4. Write Output

```python
df.write.mode("overwrite").json("output_path")
df.write.mode("overwrite").parquet("output_path")
df.write.mode("overwrite").option("header", True).csv("output_path")
```

### 5. Use Iceberg Tables

Iceberg is pre-loaded in Glue 5.0 — no additional config needed.

```python
spark.sql("CREATE TABLE IF NOT EXISTS default.customers_iceberg USING iceberg AS SELECT * FROM customers")
```

### 6. Working Directory

Notebooks are stored in `jupyter_workspace/` which is mapped to `/home/hadoop/workspace/jupyter_workspace/` inside the container. This directory persists on the host at `C:\dev\AWS-Data-Engineering-June\spark-development\jupyter_workspace\`.

## Using OpenCode

- **Web UI**: http://localhost:4096 — full chat interface
- **Notebook**: `!opencode <prompt>` in a cell
- **Terminal**: Run `opencode` in Jupyter Lab terminal (TUI mode)
- **API**: `requests.get("http://localhost:4096/global/health")`

On first launch, OpenCode will prompt you to select an LLM provider.

## Ports

| Port | Service              |
|------|----------------------|
| 8888 | Jupyter Lab          |
| 4096 | OpenCode Web         |
| 4040 | Spark UI            |
