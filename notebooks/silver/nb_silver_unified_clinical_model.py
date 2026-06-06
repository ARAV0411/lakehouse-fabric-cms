# Fabric notebook source
# Attach to: silver_lakehouse
# Reads from: bronze_lakehouse (cross-lakehouse read via 3-part name)
# Writes to:  silver_lakehouse (current attached lakehouse)

# %% [markdown]
# ## Silver: Unified Clinical Model (UCM)
#
# Transforms raw Bronze EHR tables into cleansed Fact + Dimension tables
# following the Unified Clinical Model pattern.
#
# ### Tables produced
# | Silver Table                   | Source Bronze Tables                        |
# |-------------------------------|---------------------------------------------|
# | dim_patient                   | ehr_patient, _2, _3, _4, _race          |
# | dim_location                  | ehr_dep, ehr_sa, ehr_loc        |
# | dim_provider                  | ehr_ser, ehr_emp                    |
# | fact_inpatient_admission      | ehr_f_ip_hsp_admission, ehr_pat_enc_hsp |
# | fact_readmission_link         | ehr_f_ip_readmission_link               |
# | fact_ed_encounter             | ehr_f_ed_encounters                     |

# %%
dbutils.widgets.text("reporting_date", "")

from pyspark.sql import functions as F
from pyspark.sql.functions import (
    col, coalesce, to_date, to_timestamp, trim, upper, lower,
    when, lit, datediff, current_timestamp, concat_ws
)
from delta.tables import DeltaTable
import sys
sys.path.insert(0, "/lakehouse/default/Files/utils")

# Re-use V-Order settings
spark.conf.set("spark.sql.parquet.vorder.enabled", "true")
spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")
spark.conf.set("spark.sql.adaptive.enabled", "true")

BRONZE = "bronze_lakehouse"   # Cross-lakehouse reference
SILVER = "silver_lakehouse"   # Attached lakehouse (default catalog)

# %%
# ============================================================
# HELPER: MERGE UPSERT
# ============================================================
def upsert(source_df, target_table, merge_keys):
    full_name = f"{SILVER}.{target_table}"
    try:
        spark.sql(f"DESCRIBE TABLE {full_name}")
        table_exists = True
    except Exception:
        table_exists = False

    if not table_exists:
        (
            source_df.write
            .format("delta")
            .option("delta.parquet.vorder.enabled", "true")
            .saveAsTable(full_name)
        )
        print(f"[SILVER] CREATED {full_name}: {source_df.count():,} rows")
        return

    cond = " AND ".join([f"t.{k} = s.{k}" for k in merge_keys])
    (
        DeltaTable.forName(spark, full_name).alias("t")
        .merge(source_df.alias("s"), cond)
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
    hist = DeltaTable.forName(spark, full_name).history(1) \
                     .select("operationMetrics").collect()[0][0]
    print(f"[SILVER] MERGED {full_name}: +{hist.get('numTargetRowsInserted',0)} ins / {hist.get('numTargetRowsUpdated',0)} upd")


# %%
# ============================================================
# 1. dim_patient
# Source: PATIENT + PATIENT_2 + PATIENT_3 + PATIENT_4 + PATIENT_RACE
# ============================================================
print("[SILVER] Building dim_patient ...")

p1 = spark.table(f"{BRONZE}.ehr_patient")
p3 = spark.table(f"{BRONZE}.ehr_patient_3").select("PAT_ID", "IS_TEST_PAT_YN")
p4 = spark.table(f"{BRONZE}.ehr_patient_4").select(
    "PAT_ID", "GENDER_IDENTITY_C", "SEX_ASGN_AT_BIRTH_C"
)

dim_patient = (
    p1
    .join(p3, "PAT_ID", "left")
    .join(p4, "PAT_ID", "left")
    .filter(
        (col("IS_TEST_PAT_YN") != "Y") &
        (~col("PAT_NAME").startswith("TEST,")) &
        (~col("PAT_NAME").startswith("ZZ"))
    )
    .select(
        col("PAT_ID").alias("patient_id"),
        col("PAT_MRN_ID").alias("mrn"),
        col("PAT_LAST_NAME").alias("last_name"),
        col("PAT_FIRST_NAME").alias("first_name"),
        col("PAT_MIDDLE_NAME").alias("middle_name"),
        to_date("BIRTH_DATE").alias("birth_date"),
        to_date("DEATH_DATE").alias("death_date"),
        col("SEX_C").alias("sex_code"),
        coalesce(col("GENDER_IDENTITY_C"), lit("UNKNOWN")).alias("gender_identity_code"),
        coalesce(col("SEX_ASGN_AT_BIRTH_C"), lit("UNKNOWN")).alias("sex_at_birth_code"),
        col("LANGUAGE_C").alias("language_code"),
        col("MARITAL_STATUS_C").alias("marital_status_code"),
        col("ZIP").alias("zip_code"),
        col("STATE_C").alias("state_code"),
        col("ETHNIC_GROUP_C").alias("ethnicity_code"),
        col("CUR_PCP_PROV_ID").alias("pcp_provider_id"),
        col("CUR_PRIM_LOC_ID").alias("primary_location_id"),
        to_date("REC_CREATE_DATE").alias("record_create_date"),
        to_date("UPDATE_DATE").alias("last_updated_date"),
    )
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(dim_patient, "dim_patient", ["patient_id"])

# %%
# ============================================================
# 2. dim_location
# Source: ehr_dep + ehr_sa + ehr_loc
# ============================================================
print("[SILVER] Building dim_location ...")

dep = spark.table(f"{BRONZE}.ehr_dep").select(
    col("DEPARTMENT_ID").alias("department_id"),
    col("DEPARTMENT_NAME").alias("department_name"),
    col("DEPT_ABBREVIATION").alias("department_abbr"),
    col("SPECIALTY").alias("specialty"),
    col("SERV_AREA_ID").alias("service_area_id"),
)
sa = spark.table(f"{BRONZE}.ehr_sa").select(
    col("SERV_AREA_ID").alias("service_area_id"),
    col("SERV_AREA_NAME").alias("service_area_name"),
)
loc = spark.table(f"{BRONZE}.ehr_loc").select(
    col("LOC_ID").alias("location_id"),
    col("LOC_NAME").alias("location_name"),
)

dim_location = (
    dep
    .join(sa, "service_area_id", "left")
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(dim_location, "dim_location", ["department_id"])

# %%
# ============================================================
# 3. dim_provider
# Source: ehr_ser
# ============================================================
print("[SILVER] Building dim_provider ...")

ser = spark.table(f"{BRONZE}.ehr_ser")

dim_provider = (
    ser.select(
        col("PROV_ID").alias("provider_id"),
        col("PROV_NAME").alias("provider_name"),
        col("CLINICIAN_TITLE").alias("title"),
        col("NPI").alias("npi"),
        col("PROV_TYPE").alias("provider_type"),
        col("ACTIVE_STATUS").alias("active_status"),
        col("PRIMARY_SPECIALTY_C").alias("primary_specialty_code"),
        col("DEPARTMENT_ID").alias("primary_department_id"),
    )
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(dim_provider, "dim_provider", ["provider_id"])

# %%
# ============================================================
# 4. fact_inpatient_admission
# Source: ehr_f_ip_hsp_admission + ehr_pat_enc_hsp
# Business Rule: DISCHARGE_DATE null → use HOSP_DISCH_DTTM date part; still null → exclude (open stay)
# ============================================================
print("[SILVER] Building fact_inpatient_admission ...")

fipa = spark.table(f"{BRONZE}.ehr_f_ip_hsp_admission")
peh  = spark.table(f"{BRONZE}.ehr_pat_enc_hsp").select(
    "PAT_ENC_CSN_ID", "DISCH_DISP_C", "DISCH_DEST_C", "ADM_SOURCE_C",
    "HOSP_ADMSN_TIME", "HOSP_DISCHRG_TIME"
)
p3   = spark.table(f"{BRONZE}.ehr_patient_3").select("PAT_ID", "IS_TEST_PAT_YN")

fact_inpatient_admission = (
    fipa
    .join(peh, "PAT_ENC_CSN_ID", "left")
    .join(p3,  "PAT_ID",         "left")
    .filter(col("IS_TEST_PAT_YN") != "Y")
    .filter(col("HOSP_ADM_DATE").isNotNull())
    .select(
        # Keys
        col("PAT_ENC_CSN_ID").alias("encounter_csn"),
        col("PAT_ID").alias("patient_id"),
        col("HSP_ACCOUNT_ID").alias("hospital_account_id"),

        # Admission
        to_date("HOSP_ADM_DATE").alias("admit_date"),
        to_timestamp("HOSP_ADM_DTTM").alias("admit_datetime"),
        col("ADM_DEPT_ID").alias("admit_department_id"),
        col("ADM_PROV_ID").alias("admit_provider_id"),
        col("ADM_ATND_PROV_ID").alias("admit_attending_provider_id"),
        col("ADM_SOURCE_C").alias("admit_source_code"),
        col("HOSPITAL_SERVICE_C").alias("hospital_service_code"),

        # Discharge — null-safe: coalesce HOSP_DISCH_DATE from HOSP_DISCH_DTTM
        coalesce(
            to_date("HOSP_DISCH_DATE"),
            to_date(to_timestamp("HOSP_DISCH_DTTM"))
        ).alias("discharge_date"),
        to_timestamp("HOSP_DISCH_DTTM").alias("discharge_datetime"),
        col("DISCH_DEPT_ID").alias("discharge_department_id"),
        col("DISCH_PROV_ID").alias("discharge_provider_id"),
        col("DISCH_ATND_PROV_ID").alias("discharge_attending_provider_id"),
        col("DISCHARGE_DISPOSITION_C").alias("discharge_disposition_code"),
        col("DISCH_LEFT_AMA_BOOL").alias("left_ama_flag"),
        col("DISCH_DECEASED_BOOL").alias("deceased_at_discharge_flag"),
        col("POINT_OF_ORIGIN_C").alias("point_of_origin_code"),

        # DRG / Classification
        col("FINAL_DRG_ID").alias("drg_id"),
        col("FINAL_DRG_TYPE_ID").alias("drg_type_id"),
        col("FINAL_DRG_WEIGHT").alias("drg_weight"),

        # LOS — calculated from timestamps for accuracy
        coalesce(
            col("LENGTH_OF_STAY"),
            datediff(
                coalesce(to_date("HOSP_DISCH_DATE"), to_date(to_timestamp("HOSP_DISCH_DTTM"))),
                to_date("HOSP_ADM_DATE")
            )
        ).alias("length_of_stay_days"),
        col("INP_LENGTH_OF_STAY").alias("inpatient_los_days"),
        col("EXP_LENGTH_OF_STAY").alias("expected_los_days"),
        col("SHORT_STAY_BOOL").alias("short_stay_flag"),

        # Payor
        col("PRIMARY_PAYOR_ID").alias("primary_payor_id"),
        col("PRIMARY_BENEFIT_PLAN_ID").alias("primary_benefit_plan_id"),

        # Risk / Severity
        col("SEVERITY_OF_ILLNESS_C").alias("severity_of_illness_code"),
        col("RISK_OF_MORTALITY_C").alias("risk_of_mortality_code"),

        # Age at admission
        col("PAT_AGE_YEARS_AT_ADMISSION").alias("patient_age_at_admission"),

        # Epic readmission measure flags (pre-calculated by Epic)
        col("INDEX_ADMSN_DEFINITION_GRP").alias("epic_index_admission_group"),
        col("READMIT_ADMSN_DEFINITION_GRP").alias("epic_readmit_group"),
        col("MORTALITY_NUM_DEFINITION_GRP").alias("epic_mortality_numerator_group"),
        col("MORTALITY_DENOM_DEFINITION_GRP").alias("epic_mortality_denominator_group"),
    )
    # Exclude still-open admissions from measure calculations
    .filter(col("discharge_date").isNotNull())
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(fact_inpatient_admission, "fact_inpatient_admission", ["encounter_csn"])

# %%
# ============================================================
# 5. fact_readmission_link
# Source: ehr_f_ip_readmission_link
# Epic pre-calculates readmission pairs in F_IP_READMISSION_LINK
# ============================================================
print("[SILVER] Building fact_readmission_link ...")

readlink = spark.table(f"{BRONZE}.ehr_f_ip_readmission_link")
p3       = spark.table(f"{BRONZE}.ehr_patient_3").select("PAT_ID", "IS_TEST_PAT_YN")

fact_readmission_link = (
    readlink
    .join(p3, "PAT_ID", "left")
    .filter(col("IS_TEST_PAT_YN") != "Y")
    .select(
        col("FIRST_ADMIT_PAT_ENC_CSN_ID").alias("index_encounter_csn"),
        col("READMIT_PAT_ENC_CSN_ID").alias("readmit_encounter_csn"),
        col("PAT_ID").alias("patient_id"),
        to_timestamp("FIRST_ADMIT_DTTM").alias("index_admit_datetime"),
        to_timestamp("FIRST_DISCH_DTTM").alias("index_discharge_datetime"),
        to_timestamp("READMIT_ADMIT_DTTM").alias("readmit_admit_datetime"),
        to_timestamp("READMIT_DISCH_DTTM").alias("readmit_discharge_datetime"),
        col("Readmit_in_Hours").cast("integer").alias("readmit_in_hours"),
        col("Readmit_in_Days").cast("integer").alias("readmit_in_days"),

        # Index admission context
        col("FIRSTADMIT_DISCH_DISP_C").alias("index_discharge_disposition_code"),
        col("FIRSTADMIT_DISCH_DEST_C").alias("index_discharge_destination_code"),
        col("FIRSTADMIT_ADMIT_SOURCE_C").alias("index_admit_source_code"),
        col("FIRSTADMIT_DEPARTMENT_ID").alias("index_department_id"),

        # Readmission context
        col("READMIT_DISCH_DISP_C").alias("readmit_discharge_disposition_code"),
        col("READMIT_ADMIT_SOURCE_C").alias("readmit_admit_source_code"),
        col("READMIT_DEPARTMENT_ID").alias("readmit_department_id"),
    )
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(fact_readmission_link, "fact_readmission_link", ["index_encounter_csn", "readmit_encounter_csn"])

# %%
# ============================================================
# 6. fact_ed_encounter
# Source: ehr_f_ed_encounters
# ============================================================
print("[SILVER] Building fact_ed_encounter ...")

fede = spark.table(f"{BRONZE}.ehr_f_ed_encounters")
p3   = spark.table(f"{BRONZE}.ehr_patient_3").select("PAT_ID", "IS_TEST_PAT_YN")

fact_ed_encounter = (
    fede
    .join(p3, "PAT_ID", "left")
    .filter(col("IS_TEST_PAT_YN") != "Y")
    .select(
        col("PAT_ENC_CSN_ID").alias("encounter_csn"),
        col("PAT_ID").alias("patient_id"),
        col("HOSPITAL_ACCOUNT_ID").alias("hospital_account_id"),

        to_date("ADT_ARRIVAL_DATE").alias("arrival_date"),
        to_timestamp("ADT_ARRIVAL_DTTM").alias("arrival_datetime"),
        col("MEANS_OF_ARRIVAL_C").alias("arrival_means_code"),
        col("ACUITY_LEVEL_C").alias("acuity_level_code"),
        col("AGE_AT_ARRIVAL_YEARS").alias("age_at_arrival_years"),
        col("AGE_AT_ARRIVAL_MONTHS").alias("age_at_arrival_months"),

        col("PRIMARY_DX_ID").alias("primary_dx_id"),
        col("NUM_CHIEF_COMPLAINTS_ENC").alias("chief_complaint_count"),

        col("ED_DISPOSITION_C").alias("ed_disposition_code"),
        to_timestamp("ED_DISPOSITION_DTTM").alias("ed_disposition_datetime"),
        col("DISCHARGE_DISPOSITION_C").alias("discharge_disposition_code"),
        col("DISCHARGE_DESTINATION_C").alias("discharge_destination_code"),

        to_date("HOSPITAL_DISCHARGE_DATE").alias("discharge_date"),
        to_timestamp("HOSPITAL_DISCHARGE_DTTM").alias("discharge_datetime"),

        # Bounceback context: previous HSP encounter
        col("PREV_HSP_PAT_ENC_CSN_ID").alias("prev_hsp_encounter_csn"),
        col("PREV_HSP_ENC_DATEDIFF").cast("integer").alias("days_since_prev_hsp_encounter"),
        col("PREV_HSP_ENC_HOURDIFF").cast("integer").alias("hours_since_prev_hsp_encounter"),
        col("PREV_HSP_ENC_INPATIENT_YN").alias("prev_was_inpatient_flag"),

        # Inpatient transition
        to_timestamp("INPATIENT_ADMISSION_DTTM").alias("inpatient_admission_datetime"),
        col("INPATIENT_PAT_ENC_CSN_ID").alias("inpatient_encounter_csn"),

        col("FIRST_EMERGENCY_DEPARTMENT_ID").alias("primary_ed_department_id"),
        col("FIRST_ED_ATTEND_PROV_ID").alias("first_ed_attending_provider_id"),
        col("PCP_AT_ENC_PROV_ID").alias("pcp_at_encounter_provider_id"),
    )
    .withColumn("_silver_load_ts", current_timestamp())
)

upsert(fact_ed_encounter, "fact_ed_encounter", ["encounter_csn"])

# %%
print("[SILVER] UCM build complete.")
