# Fabric notebook source
# Attach to: bronze_lakehouse (or any lakehouse — utils are compute-only)
# Usage: %run ../utils/nb_utils_common in calling notebooks

# %% [markdown]
# ## Common Utilities
# Shared helpers for Bronze → Silver → Gold notebooks.

# %%
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, current_timestamp, lit
from delta.tables import DeltaTable
from typing import Optional
import json

spark: SparkSession = spark  # noqa — Fabric injects this


# %%
def enable_fabric_optimizations():
    """
    Enable Fabric-standard Delta write optimizations.
    V-Order is enabled by default in Fabric but set explicitly for clarity.
    Optimize Write bins data for better file sizing.
    """
    spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
    spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
    spark.conf.set("spark.microsoft.delta.optimizeWrite.binSize", "1073741824")
    spark.conf.set("spark.sql.shuffle.partitions", "auto")


# %%
def get_lakehouse_path(lakehouse_name: str, table_name: str, layer: str = "Tables") -> str:
    """
    Build the abfss path for a OneLake table.
    Fabric resolves workspace/lakehouse IDs from the notebook's attached lakehouse
    context, but explicit paths are useful for cross-lakehouse reads.
    """
    return f"Tables/{table_name}"


# %%
def delta_merge_upsert(
    spark: SparkSession,
    source_df: DataFrame,
    target_table: str,
    merge_keys: list[str],
    lakehouse: str = None,
) -> dict:
    """
    MERGE (upsert) source_df into target Delta table.
    Creates the table on first run if it doesn't exist.
    Returns row counts for monitoring.
    """
    full_table = f"{lakehouse}.{target_table}" if lakehouse else target_table

    if not _table_exists(spark, full_table):
        (
            source_df
            .write
            .format("delta")
            .option("delta.parquet.vorder.enabled", "true")
            .saveAsTable(full_table)
        )
        return {"action": "created", "rows": source_df.count()}

    merge_condition = " AND ".join(
        [f"target.{k} = source.{k}" for k in merge_keys]
    )

    dt = DeltaTable.forName(spark, full_table)
    (
        dt.alias("target")
        .merge(source_df.alias("source"), merge_condition)
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
    hist = dt.history(1).select("operationMetrics").collect()[0][0]
    return {
        "action": "merged",
        "rows_inserted": hist.get("numTargetRowsInserted", 0),
        "rows_updated": hist.get("numTargetRowsUpdated", 0),
    }


# %%
def full_replace_write(
    source_df: DataFrame,
    target_table: str,
    lakehouse: str = None,
    partition_by: Optional[list[str]] = None,
):
    """
    Overwrite the target table completely (dimension full-refresh pattern).
    """
    full_table = f"{lakehouse}.{target_table}" if lakehouse else target_table
    writer = (
        source_df
        .write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .option("delta.parquet.vorder.enabled", "true")
    )
    if partition_by:
        writer = writer.partitionBy(*partition_by)
    writer.saveAsTable(full_table)


# %%
def add_audit_columns(df: DataFrame, pipeline_run_id: str = "manual") -> DataFrame:
    """
    Append standard audit columns to any DataFrame before writing.
    """
    return df.withColumn("_fabric_load_ts", current_timestamp()) \
             .withColumn("_pipeline_run_id", lit(pipeline_run_id))


# %%
def _table_exists(spark: SparkSession, full_table_name: str) -> bool:
    try:
        spark.sql(f"DESCRIBE TABLE {full_table_name}")
        return True
    except Exception:
        return False


# %%
def log_metric(stage: str, table: str, stats: dict):
    """
    Simple structured logging — visible in Fabric notebook run output.
    """
    print(json.dumps({"stage": stage, "table": table, **stats}, default=str))
