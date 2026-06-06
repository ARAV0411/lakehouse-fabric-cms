# Fabric notebook source
# Attach to: bronze_lakehouse
# This notebook is called by 02_Ingest_EHR_Bronze pipeline via TridentNotebook activity.
# It can also be run standalone for a single table by setting the widget parameters below.

# %% [markdown]
# ## Bronze: EHR System → OneLake (Delta)
#
# Reads one EHR table per invocation (parameterized) and writes to the Bronze Lakehouse
# as a managed Delta table with V-Order optimization.
#
# | Parameter       | Description                                              |
# |-----------------|----------------------------------------------------------|
# | table_name      | EHR source table name  (e.g. F_IP_HSP_ADMISSION)   |
# | bronze_table    | Target Bronze Delta table name                           |
# | load_type       | full_replace | incremental_watermark | incremental_append|
# | custom_query    | Optional override SQL (empty string = auto-build)        |
# | watermark_col   | Column used for incremental filter (e.g. HOSP_ADM_DATE) |
# | lookback_days   | How many days back to pull for incremental loads         |
# | reporting_date  | ISO date string (pipeline().parameters.reporting_date)  |

# %%
# --- Parameters (Fabric sets these from pipeline; defaults for manual runs) ---
dbutils.widgets.text("table_name",      "F_IP_HSP_ADMISSION")
dbutils.widgets.text("bronze_table",    "ehr_f_ip_hsp_admission")
dbutils.widgets.text("load_type",       "incremental_watermark")
dbutils.widgets.text("custom_query",    "")
dbutils.widgets.text("watermark_col",   "HOSP_ADM_DATE")
dbutils.widgets.text("lookback_days",   "3")
dbutils.widgets.text("reporting_date",  "")
dbutils.widgets.text("schema_name",     "dbo")

TABLE_NAME      = dbutils.widgets.get("table_name")
BRONZE_TABLE    = dbutils.widgets.get("bronze_table")
LOAD_TYPE       = dbutils.widgets.get("load_type")
CUSTOM_QUERY    = dbutils.widgets.get("custom_query")
WATERMARK_COL   = dbutils.widgets.get("watermark_col")
LOOKBACK_DAYS   = int(dbutils.widgets.get("lookback_days") or "1")
SCHEMA_NAME     = dbutils.widgets.get("schema_name")

# %%
# --- Fabric Spark optimizations ---
spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")

# %%
# --- JDBC connection to EHR System via On-premises Data Gateway ---
# In Fabric, secrets are stored in Azure Key Vault linked to the workspace.
# Access via mssparkutils.credentials:
ehr_host  = mssparkutils.credentials.getSecret("ehr-keyvault", "ehr-host")
ehr_port  = mssparkutils.credentials.getSecret("ehr-keyvault", "ehr-port")
ehr_db    = mssparkutils.credentials.getSecret("ehr-keyvault", "ehr-database")
ehr_user  = mssparkutils.credentials.getSecret("ehr-keyvault", "ehr-username")
ehr_pwd   = mssparkutils.credentials.getSecret("ehr-keyvault", "ehr-password")

jdbc_url = f"jdbc:sqlserver://{ehr_host}:{ehr_port};databaseName={ehr_db};encrypt=true;trustServerCertificate=true"
jdbc_props = {
    "user":     ehr_user,
    "password": ehr_pwd,
    "driver":   "com.microsoft.sqlserver.jdbc.SQLServerDriver",
    "loginTimeout": "30",
    "fetchsize": "10000",
}

# %%
# --- Build the source SQL ---
if CUSTOM_QUERY:
    source_sql = CUSTOM_QUERY
elif LOAD_TYPE == "incremental_watermark" and WATERMARK_COL:
    source_sql = (
        f"SELECT * FROM {SCHEMA_NAME}.{TABLE_NAME} "
        f"WHERE {WATERMARK_COL} >= DATEADD(day, -{LOOKBACK_DAYS}, GETDATE())"
    )
elif LOAD_TYPE == "full_replace":
    source_sql = f"SELECT * FROM {SCHEMA_NAME}.{TABLE_NAME}"
else:
    source_sql = f"SELECT * FROM {SCHEMA_NAME}.{TABLE_NAME}"

print(f"[BRONZE] Table: {TABLE_NAME} | Load: {LOAD_TYPE} | Query: {source_sql[:120]}...")

# %%
# --- Read from EHR via JDBC ---
# Wrap in parens so Spark treats it as a subquery
source_df = (
    spark.read
    .format("jdbc")
    .option("url", jdbc_url)
    .option("query", source_sql)
    .option("user",     ehr_user)
    .option("password", ehr_pwd)
    .option("driver",   "com.microsoft.sqlserver.jdbc.SQLServerDriver")
    .option("fetchsize", "10000")
    .load()
)

row_count = source_df.count()
print(f"[BRONZE] Rows read from EHR: {row_count:,}")

if row_count == 0:
    print(f"[BRONZE] WARNING: Zero rows returned for {TABLE_NAME}. Skipping write.")
    dbutils.notebook.exit(f"SKIP:0 rows for {TABLE_NAME}")

# %%
# --- Add audit metadata ---
from pyspark.sql.functions import current_timestamp, lit
source_df = (
    source_df
    .withColumn("_bronze_load_ts", current_timestamp())
    .withColumn("_source_table",   lit(f"{SCHEMA_NAME}.{TABLE_NAME}"))
    .withColumn("_load_type",      lit(LOAD_TYPE))
)

# %%
# --- Write to Bronze Lakehouse ---
write_mode = "overwrite" if LOAD_TYPE == "full_replace" else "append"

(
    source_df
    .write
    .format("delta")
    .mode(write_mode)
    .option("mergeSchema",                     "true")
    .option("delta.parquet.vorder.enabled",    "true")
    .option("overwriteSchema",                 str(LOAD_TYPE == "full_replace").lower())
    .saveAsTable(BRONZE_TABLE)
)

print(f"[BRONZE] Written {row_count:,} rows to bronze_lakehouse.{BRONZE_TABLE} (mode={write_mode})")

# %%
# --- Return metrics to pipeline (visible in Activity Output) ---
import json
result = json.dumps({
    "table":     TABLE_NAME,
    "bronze":    BRONZE_TABLE,
    "rows":      row_count,
    "load_type": LOAD_TYPE,
    "mode":      write_mode,
})
print(result)
dbutils.notebook.exit(result)
