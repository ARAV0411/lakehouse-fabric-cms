-- Bronze Layer DDL
-- These tables are managed Delta tables created automatically by the ingest notebook.
-- Run this DDL manually only if you need to pre-create schema or restore.
-- All tables reside in: bronze_lakehouse (Fabric Lakehouse workspace item)

-- ============================================================
-- PATIENT CORE
-- ============================================================

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_patient (
    PAT_ID              STRING       NOT NULL,
    PAT_MRN_ID          STRING,
    PAT_NAME            STRING,
    PAT_LAST_NAME       STRING,
    PAT_FIRST_NAME      STRING,
    PAT_MIDDLE_NAME     STRING,
    PAT_NAME_SUFFIX_C   STRING,
    BIRTH_DATE          DATE,
    DEATH_DATE          DATE,
    SEX_C               STRING,
    MARITAL_STATUS_C    STRING,
    LANGUAGE_C          STRING,
    RELIGION_C          STRING,
    ETHNIC_GROUP_C      STRING,
    ADD_LINE_1          STRING,
    ADD_LINE_2          STRING,
    CITY                STRING,
    STATE_C             STRING,
    ZIP                 STRING,
    COUNTRY_C           STRING,
    HOME_PHONE          STRING,
    WORK_PHONE          STRING,
    EMAIL_ADDRESS       STRING,
    CUR_PCP_PROV_ID     STRING,
    CUR_PRIM_LOC_ID     STRING,
    SSN                 STRING,  -- PII — mask in Silver
    REC_CREATE_DATE     DATE,
    UPDATE_DATE         DATE,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES (
    'delta.parquet.vorder.enabled' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.autoOptimize.autoCompact' = 'true'
);

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_patient_3 (
    PAT_ID              STRING  NOT NULL,
    IS_TEST_PAT_YN      STRING,
    CREATE_INSTANT_UTC  TIMESTAMP,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_pat_merge_history (
    PAT_ID              STRING  NOT NULL,
    PATIENT_MRG_HIST    STRING,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_identity_id_hx (
    OLD_PAT_ID          STRING  NOT NULL,
    ID_TYPE_HX          STRING  NOT NULL,
    ID_HX               STRING,
    IDENTITY_NEW_ID     STRING,
    ID_CHG_TYPE_C       STRING,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

-- ============================================================
-- ENCOUNTER FACTS
-- ============================================================

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_f_ip_hsp_admission (
    PAT_ENC_CSN_ID                  LONG    NOT NULL,
    PAT_ID                          STRING,
    HSP_ACCOUNT_ID                  LONG,
    HOSP_ADM_DATE                   DATE,
    HOSP_ADM_DTTM                   TIMESTAMP,
    INP_ADM_DTTM                    TIMESTAMP,
    HOSP_DISCH_DATE                 DATE,
    HOSP_DISCH_DTTM                 TIMESTAMP,
    ADM_DEPT_ID                     LONG,
    DISCH_DEPT_ID                   LONG,
    ADM_PROV_ID                     STRING,
    ADM_ATND_PROV_ID                STRING,
    DISCH_PROV_ID                   STRING,
    DISCH_ATND_PROV_ID              STRING,
    HOSPITAL_SERVICE_C              STRING,
    DISCHARGE_DISPOSITION_C         STRING,
    POINT_OF_ORIGIN_C               STRING,
    DISCH_DECEASED_BOOL             BOOLEAN,
    DISCH_LEFT_AMA_BOOL             BOOLEAN,
    FINAL_DRG_ID                    STRING,
    FINAL_DRG_TYPE_ID               STRING,
    FINAL_DRG_WEIGHT                DOUBLE,
    LENGTH_OF_STAY                  DOUBLE,
    INP_LENGTH_OF_STAY              DOUBLE,
    EXP_LENGTH_OF_STAY              DOUBLE,
    SHORT_STAY_BOOL                 BOOLEAN,
    PRIMARY_PAYOR_ID                STRING,
    PRIMARY_BENEFIT_PLAN_ID         STRING,
    SEVERITY_OF_ILLNESS_C           STRING,
    RISK_OF_MORTALITY_C             STRING,
    PAT_AGE_YEARS_AT_ADMISSION      INT,
    PAT_AGE_YEARS_AT_DISCHARGE      INT,
    INDEX_ADMSN_DEFINITION_GRP      STRING,
    READMIT_ADMSN_DEFINITION_GRP    STRING,
    MORTALITY_NUM_DEFINITION_GRP    STRING,
    MORTALITY_DENOM_DEFINITION_GRP  STRING,
    _bronze_load_ts                 TIMESTAMP,
    _source_table                   STRING,
    _load_type                      STRING
)
USING DELTA
PARTITIONED BY (HOSP_ADM_DATE)
TBLPROPERTIES (
    'delta.parquet.vorder.enabled' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true'
);

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_f_ip_readmission_link (
    FIRST_ADMIT_PAT_ENC_CSN_ID      LONG    NOT NULL,
    READMIT_PAT_ENC_CSN_ID          LONG    NOT NULL,
    PAT_ID                          STRING,
    FIRST_ADMIT_DTTM                TIMESTAMP,
    FIRST_DISCH_DTTM                TIMESTAMP,
    READMIT_ADMIT_DTTM              TIMESTAMP,
    READMIT_DISCH_DTTM              TIMESTAMP,
    Readmit_in_Hours                INT,
    Readmit_in_Days                 INT,
    FIRSTADMIT_DISCH_CODE_C         STRING,
    FIRSTADMIT_DISCH_DEST_C         STRING,
    FIRSTADMIT_DISCH_DISP_C         STRING,
    FIRSTADMIT_ADMIT_SOURCE_C       STRING,
    FIRSTADMIT_DEPARTMENT_ID        LONG,
    FIRSTADMIT_HSP_ACCOUNT_ID       LONG,
    READMIT_DISCH_CODE_C            STRING,
    READMIT_DISCH_DEST_C            STRING,
    READMIT_DISCH_DISP_C            STRING,
    READMIT_ADMIT_SOURCE_C          STRING,
    READMIT_DEPARTMENT_ID           LONG,
    READMIT_HSP_ACCOUNT_ID          LONG,
    _bronze_load_ts                 TIMESTAMP,
    _source_table                   STRING,
    _load_type                      STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_f_ed_encounters (
    PAT_ENC_CSN_ID                  LONG    NOT NULL,
    PAT_ID                          STRING,
    HOSPITAL_ACCOUNT_ID             LONG,
    ADT_ARRIVAL_DATE                DATE,
    ADT_ARRIVAL_DTTM                TIMESTAMP,
    MEANS_OF_ARRIVAL_C              STRING,
    AMBULANCE_CODE_C                STRING,
    ACUITY_LEVEL_C                  STRING,
    AGE_AT_ARRIVAL_YEARS            INT,
    AGE_AT_ARRIVAL_MONTHS           INT,
    FIRST_CHIEF_COMPLAINT_ID        LONG,
    NUM_CHIEF_COMPLAINTS_ENC        INT,
    PRIMARY_DX_ID                   LONG,
    NUM_DX_ENC                      INT,
    ED_DISPOSITION_C                STRING,
    ED_DISPOSITION_DTTM             TIMESTAMP,
    DISCHARGE_DISPOSITION_C         STRING,
    DISCHARGE_DESTINATION_C         STRING,
    HOSPITAL_DISCHARGE_DATE         DATE,
    HOSPITAL_DISCHARGE_DTTM         TIMESTAMP,
    INPATIENT_ADMISSION_DTTM        TIMESTAMP,
    INPATIENT_PAT_ENC_CSN_ID        LONG,
    PREV_HSP_PAT_ENC_CSN_ID         LONG,
    PREV_HSP_ENC_INPATIENT_YN       STRING,
    PREV_HSP_ENC_DATEDIFF           INT,
    PREV_HSP_ENC_HOURDIFF           INT,
    FIRST_EMERGENCY_DEPARTMENT_ID   LONG,
    FIRST_ED_ATTEND_PROV_ID         STRING,
    PCP_AT_ENC_PROV_ID              STRING,
    _bronze_load_ts                 TIMESTAMP,
    _source_table                   STRING,
    _load_type                      STRING
)
USING DELTA
PARTITIONED BY (ADT_ARRIVAL_DATE)
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

-- ============================================================
-- REFERENCE DIMENSIONS
-- ============================================================

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_dep (
    DEPARTMENT_ID       LONG    NOT NULL,
    DEPARTMENT_NAME     STRING,
    EXTERNAL_NAME       STRING,
    DEPT_ABBREVIATION   STRING,
    SPECIALTY           STRING,
    SERV_AREA_ID        LONG,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_sa (
    SERV_AREA_ID        LONG    NOT NULL,
    SERV_AREA_NAME      STRING,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS bronze_lakehouse.ehr_ser (
    PROV_ID             STRING  NOT NULL,
    PROV_NAME           STRING,
    CLINICIAN_TITLE     STRING,
    NPI                 STRING,
    PROV_TYPE           STRING,
    ACTIVE_STATUS       STRING,
    PRIMARY_SPECIALTY_C STRING,
    DEPARTMENT_ID       LONG,
    _bronze_load_ts     TIMESTAMP,
    _source_table       STRING,
    _load_type          STRING
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');
