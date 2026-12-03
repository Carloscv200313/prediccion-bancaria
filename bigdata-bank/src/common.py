from pyspark.sql import SparkSession

HDFS = "hdfs://namenode:9000"
BASE = f"{HDFS}/bigdata/bank"
OUT = "/workspace/output"


def get_spark(app: str) -> SparkSession:
    return (
        SparkSession.builder.appName(app)
        .master("spark://spark-master:7077")
        .config("spark.driver.host", "spark-client")
        .config("spark.driver.bindAddress", "0.0.0.0")
        .config("spark.driver.memory", "2g")
        .config("spark.executor.memory", "2g")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
