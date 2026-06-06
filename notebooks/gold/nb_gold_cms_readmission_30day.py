# Fabric notebook source
# Attach to: gold_lakehouse
# Reads from: silver_lakehouse (cross-lakehouse)
# Writes to:  gold_lakehouse.gold_cms_readmission_30day
#
# CMS Measure: Hospital 30-Day All-Cause Unplanned Readmission (HRRP)
# Denominator: Inpatient admissions, discharged alive, not AMA, age ≥18
# Numerator:   Unplanned readmission within 30 days of index discharge
# Exclusions:  Planned readmissions (see ZC discharge disposition codes)

# %%
dbutils.widgets.text("measure_code",    "HRRP_READMISSION_30D")
dbutils.widgets.text("reporting_date",  "")
dbutils.widgets.text("lookback_days",   "35")
dbutils.widgets.text("gold_table",      "gold_cms_readmission_30day")

MEASURE_CODE   = dbutils.widgets.get("measure_code")
REPORTING_DATE = dbutils.widgets.get("reporting_date") or "current_date()"
LOOKBACK_DAYS  = int(dbutils.widgets.get("lookback_days") or "35")
GOLD_TABLE     = dbutils.widgets.get("gold_table")

# %%
from pyspark.sql import functions as F
from pyspark.sql.functions import (
    col, to_date, lit, datediff, when, count, countDistinct,
    current_timestamp, expr, round as spark_round
)
from delta.tables import DeltaTable

spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
spark.conf.set("spark.sql.adaptive.enabled", "true")

SILVER = "silver_lakehouse"
GOLD   = "gold_lakehouse"

# %%
# ============================================================
# 1. LOAD SILVER FACTS
# ============================================================
print(f"[GOLD] Loading silver facts (lookback={LOOKBACK_DAYS} days)...")

admissions = spark.table(f"{SILVER}.fact_inpatient_admission")
readmit    = spark.table(f"{SILVER}.fact_readmission_link")
patients   = spark.table(f"{SILVER}.dim_patient")
providers  = spark.table(f"{SILVER}.dim_provider")

# %%
# ============================================================
# 2. DENOMINATOR
# Eligible index admissions:
#   - Discharged within the lookback window
#   - Discharged alive (not deceased at discharge)
#   - Not left AMA
#   - Age ≥ 18 at admission
#   - Discharge disposition NOT in planned transfer codes
# ============================================================
print("[GOLD] Computing denominator ...")

PLANNED_DISCH_DISP_CODES = [
    "2",   # Transferred to short-term hospital (planned)
    "5",   # Left AMA (handled separately by left_ama_flag)
    "20",  # Expired / died (excluded via deceased flag)
    "21",  # Discharged/transferred to court/law enforcement
]

denom_df = (
    admissions
    .filter(col("discharge_date").isNotNull())
    .filter(
        expr(f"discharge_date >= date_sub(current_date(), {LOOKBACK_DAYS})")
    )
    .filter(col("deceased_at_discharge_flag") != True)
    .filter(col("left_ama_flag") != True)
    .filter(col("patient_age_at_admission") >= 18)
    .filter(~col("discharge_disposition_code").isin(PLANNED_DISCH_DISP_CODES))
    .select(
        col("encounter_csn").alias("index_encounter_csn"),
        col("patient_id"),
        col("admit_date"),
        col("discharge_date"),
        col("discharge_disposition_code"),
        col("drg_id"),
        col("drg_weight"),
        col("length_of_stay_days"),
        col("primary_payor_id"),
        col("hospital_service_code"),
        col("admit_department_id"),
        col("discharge_attending_provider_id"),
        col("patient_age_at_admission"),
        col("epic_index_admission_group"),
        col("severity_of_illness_code"),
        col("risk_of_mortality_code"),
    )
    .withColumn("in_denominator", lit(True))
)

denom_count = denom_df.count()
print(f"[GOLD] Denominator: {denom_count:,} index admissions")

# %%
# ============================================================
# 3. NUMERATOR
# Unplanned readmissions within 30 days of index discharge.
# Use Epic's F_IP_READMISSION_LINK (silver.fact_readmission_link)
# which already pairs index → readmission episodes.
# Apply additional filter: readmit_in_days <= 30 (30-day window)
# Exclude planned readmissions by checking readmission admit source / disposition.
# ============================================================
print("[GOLD] Computing numerator ...")

PLANNED_READMIT_SOURCES = [
    "2",   # Referred from another hospital (planned transfer)
    "5",   # Born in this hospital (maternity)
]

numerator_df = (
    readmit
    .filter(col("readmit_in_days").between(0, 30))
    .filter(col("readmit_admit_source_code").isNull() |
            ~col("readmit_admit_source_code").isin(PLANNED_READMIT_SOURCES))
    .select(
        col("index_encounter_csn"),
        col("readmit_encounter_csn"),
        col("patient_id"),
        col("readmit_admit_datetime"),
        col("readmit_in_days").alias("days_to_readmission"),
    )
    .withColumn("in_numerator", lit(True))
)

numer_count = numerator_df.count()
print(f"[GOLD] Numerator: {numer_count:,} readmissions within 30 days")

# %%
# ============================================================
# 4. STAR SCHEMA ASSEMBLY — Patient grain
# One row per index admission. Numerator flag if readmitted.
# ============================================================
print("[GOLD] Assembling star schema ...")

patient_snap = patients.select(
    col("patient_id"),
    col("birth_date"),
    col("zip_code"),
    col("state_code"),
    col("ethnicity_code"),
    col("sex_code"),
)

provider_snap = providers.select(
    col("provider_id"),
    col("provider_name"),
    col("primary_specialty_code"),
    col("npi"),
)

gold_df = (
    denom_df
    .join(numerator_df.select("index_encounter_csn", "readmit_encounter_csn",
                              "days_to_readmission", "in_numerator"),
          "index_encounter_csn", "left")
    .join(patient_snap, "patient_id", "left")
    .join(
        provider_snap.withColumnRenamed("provider_id", "discharge_attending_provider_id"),
        "discharge_attending_provider_id", "left"
    )
    .select(
        # Measure metadata
        lit(MEASURE_CODE).alias("measure_code"),
        lit("HRRP").alias("measure_program"),
        F.current_date().alias("report_run_date"),

        # Encounter grain
        col("index_encounter_csn"),
        col("readmit_encounter_csn"),
        col("patient_id"),

        # Measure result per encounter
        col("in_denominator"),
        coalesce(col("in_numerator"), lit(False)).alias("in_numerator"),
        col("days_to_readmission"),

        # Admission details for slicing/dicing in reports
        col("admit_date"),
        col("discharge_date"),
        col("drg_id"),
        col("drg_weight"),
        col("length_of_stay_days"),
        col("primary_payor_id"),
        col("hospital_service_code"),
        col("admit_department_id"),
        col("patient_age_at_admission"),
        col("severity_of_illness_code"),
        col("risk_of_mortality_code"),
        col("discharge_disposition_code"),
        col("epic_index_admission_group"),

        # Patient demographics (for disparity reporting)
        col("birth_date"),
        col("zip_code"),
        col("state_code"),
        col("ethnicity_code"),
        col("sex_code"),

        # Attending provider
        col("discharge_attending_provider_id"),
        col("provider_name").alias("discharge_attending_name"),
        col("primary_specialty_code").alias("attending_specialty_code"),
        col("npi").alias("attending_npi"),

        # Audit
        current_timestamp().alias("_gold_load_ts"),
    )
)

# %%
# ============================================================
# 5. AGGREGATE SUMMARY — Measure rate by reporting period
# Used by hdp-api SQL endpoint for dashboard cards
# ============================================================
print("[GOLD] Computing aggregate summary ...")

summary_df = (
    gold_df
    .groupBy(
        "measure_code",
        "report_run_date",
        "hospital_service_code",
        "admit_department_id",
        "discharge_attending_provider_id",
        "primary_payor_id",
    )
    .agg(
        count("index_encounter_csn").alias("denominator"),
        F.sum(col("in_numerator").cast("integer")).alias("numerator"),
        spark_round(
            F.sum(col("in_numerator").cast("integer")) * 100.0 / count("index_encounter_csn"),
            2
        ).alias("readmission_rate_pct"),
        F.avg("length_of_stay_days").alias("avg_los_days"),
    )
)

# %%
# ============================================================
# 6. WRITE TO GOLD LAKEHOUSE
# Patient-grain detail table: full replace per reporting run
# ============================================================
print(f"[GOLD] Writing {GOLD_TABLE} ...")

(
    gold_df
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .option("delta.parquet.vorder.enabled", "true")
    .option("replaceWhere", f"report_run_date = current_date()")
    .saveAsTable(f"{GOLD}.{GOLD_TABLE}")
)

(
    summary_df
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .option("delta.parquet.vorder.enabled", "true")
    .option("replaceWhere", f"report_run_date = current_date()")
    .saveAsTable(f"{GOLD}.{GOLD_TABLE}_summary")
)

total = gold_df.count()
readmitted = gold_df.filter(col("in_numerator") == True).count()
rate = round(readmitted / total * 100, 2) if total > 0 else 0.0

print(f"[GOLD] Complete: {total:,} index admissions | {readmitted:,} readmitted | Rate: {rate}%")

import json
dbutils.notebook.exit(json.dumps({
    "measure_code": MEASURE_CODE,
    "denominator":  total,
    "numerator":    readmitted,
    "rate_pct":     rate,
    "gold_table":   f"{GOLD}.{GOLD_TABLE}",
}))
