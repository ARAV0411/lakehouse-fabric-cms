-- Gold Layer DDL
-- Denormalized Star Schema for CMS Quality Measure reporting
-- SQL Analytics Endpoint exposes these tables to hdp-api and Power BI
-- Managed Delta tables in: gold_lakehouse

-- ============================================================
-- READMISSION — Patient-grain detail (one row per index admission)
-- ============================================================
CREATE TABLE IF NOT EXISTS gold_lakehouse.gold_cms_readmission_30day (
    measure_code                        STRING,
    measure_program                     STRING,
    report_run_date                     DATE,

    -- Encounter keys
    index_encounter_csn                 LONG,
    readmit_encounter_csn               LONG,
    patient_id                          STRING,

    -- Measure result
    in_denominator                      BOOLEAN,
    in_numerator                        BOOLEAN,
    days_to_readmission                 INT,

    -- Admission context (dimension attributes inlined for query speed)
    admit_date                          DATE,
    discharge_date                      DATE,
    drg_id                              STRING,
    drg_weight                          DOUBLE,
    length_of_stay_days                 DOUBLE,
    primary_payor_id                    STRING,
    hospital_service_code               STRING,
    admit_department_id                 LONG,
    patient_age_at_admission            INT,
    severity_of_illness_code            STRING,
    risk_of_mortality_code              STRING,
    discharge_disposition_code          STRING,
    epic_index_admission_group          STRING,

    -- Patient demographics (for HEDIS disparity stratification)
    birth_date                          DATE,
    zip_code                            STRING,
    state_code                          STRING,
    ethnicity_code                      STRING,
    sex_code                            STRING,

    -- Attending provider
    discharge_attending_provider_id     STRING,
    discharge_attending_name            STRING,
    attending_specialty_code            STRING,
    attending_npi                       STRING,

    _gold_load_ts                       TIMESTAMP
)
USING DELTA
PARTITIONED BY (report_run_date)
TBLPROPERTIES (
    'delta.parquet.vorder.enabled'          = 'true',
    'delta.autoOptimize.optimizeWrite'      = 'true',
    'delta.autoOptimize.autoCompact'        = 'true',
    'delta.enableChangeDataFeed'            = 'true',
    'delta.columnMapping.mode'              = 'name'
);

-- ============================================================
-- READMISSION — Aggregate summary (for dashboard cards)
-- ============================================================
CREATE TABLE IF NOT EXISTS gold_lakehouse.gold_cms_readmission_30day_summary (
    measure_code                    STRING,
    report_run_date                 DATE,
    hospital_service_code           STRING,
    admit_department_id             LONG,
    discharge_attending_provider_id STRING,
    primary_payor_id                STRING,
    denominator                     LONG,
    numerator                       LONG,
    readmission_rate_pct            DOUBLE,
    avg_los_days                    DOUBLE,
    _gold_load_ts                   TIMESTAMP
)
USING DELTA
PARTITIONED BY (report_run_date)
TBLPROPERTIES (
    'delta.parquet.vorder.enabled' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true'
);

-- ============================================================
-- MEASURE REGISTRY — Lookup for hdp-api dynamic queries
-- ============================================================
CREATE TABLE IF NOT EXISTS gold_lakehouse.dim_measure_registry (
    measure_code            STRING  NOT NULL,
    cms_id                  STRING,
    title                   STRING,
    measure_type            STRING,     -- ecqm | qip | hospital_operations
    reporting_frequency     STRING,
    gold_table              STRING,
    is_enabled              BOOLEAN,
    last_computed_date      DATE,
    _gold_load_ts           TIMESTAMP
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

-- ============================================================
-- Convenience VIEW for hdp-api SQL endpoint
-- Mirrors the FHIR-style column names that hdp-api SQL templates expect
-- ============================================================
CREATE OR REPLACE VIEW gold_lakehouse.v_readmission_30day_api AS
SELECT
    measure_code,
    report_run_date                         AS reporting_period_end,
    index_encounter_csn                     AS `encounter.identifier`,
    patient_id                              AS `subject.identifier.value`,
    admit_date                              AS `period.start`,
    discharge_date                          AS `period.end`,
    in_denominator,
    in_numerator,
    days_to_readmission,
    readmit_encounter_csn,
    drg_id,
    drg_weight,
    length_of_stay_days,
    primary_payor_id,
    hospital_service_code,
    patient_age_at_admission,
    ethnicity_code,
    sex_code,
    zip_code,
    discharge_attending_provider_id,
    attending_npi
FROM gold_lakehouse.gold_cms_readmission_30day;
