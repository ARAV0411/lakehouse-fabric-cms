-- Silver Layer DDL
-- Unified Clinical Model (UCM) — cleansed, merged, SSN masked
-- Managed Delta tables in: silver_lakehouse

CREATE TABLE IF NOT EXISTS silver_lakehouse.dim_patient (
    patient_id              STRING  NOT NULL,
    mrn                     STRING,
    last_name               STRING,
    first_name              STRING,
    middle_name             STRING,
    birth_date              DATE,
    death_date              DATE,
    sex_code                STRING,
    gender_identity_code    STRING,
    sex_at_birth_code       STRING,
    language_code           STRING,
    marital_status_code     STRING,
    zip_code                STRING,
    state_code              STRING,
    ethnicity_code          STRING,
    pcp_provider_id         STRING,
    primary_location_id     STRING,
    record_create_date      DATE,
    last_updated_date       DATE,
    _silver_load_ts         TIMESTAMP
)
USING DELTA
TBLPROPERTIES (
    'delta.parquet.vorder.enabled' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.enableChangeDataFeed' = 'true'
);

CREATE TABLE IF NOT EXISTS silver_lakehouse.dim_location (
    department_id       LONG    NOT NULL,
    department_name     STRING,
    department_abbr     STRING,
    specialty           STRING,
    service_area_id     LONG,
    service_area_name   STRING,
    _silver_load_ts     TIMESTAMP
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS silver_lakehouse.dim_provider (
    provider_id             STRING  NOT NULL,
    provider_name           STRING,
    title                   STRING,
    npi                     STRING,
    provider_type           STRING,
    active_status           STRING,
    primary_specialty_code  STRING,
    primary_department_id   LONG,
    _silver_load_ts         TIMESTAMP
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS silver_lakehouse.fact_inpatient_admission (
    encounter_csn                   LONG    NOT NULL,
    patient_id                      STRING,
    hospital_account_id             LONG,
    admit_date                      DATE,
    admit_datetime                  TIMESTAMP,
    admit_department_id             LONG,
    admit_provider_id               STRING,
    admit_attending_provider_id     STRING,
    admit_source_code               STRING,
    hospital_service_code           STRING,
    discharge_date                  DATE,   -- NOT NULL in Silver (open stays excluded)
    discharge_datetime              TIMESTAMP,
    discharge_department_id         LONG,
    discharge_provider_id           STRING,
    discharge_attending_provider_id STRING,
    discharge_disposition_code      STRING,
    left_ama_flag                   BOOLEAN,
    deceased_at_discharge_flag      BOOLEAN,
    point_of_origin_code            STRING,
    drg_id                          STRING,
    drg_type_id                     STRING,
    drg_weight                      DOUBLE,
    length_of_stay_days             DOUBLE,
    inpatient_los_days              DOUBLE,
    expected_los_days               DOUBLE,
    short_stay_flag                 BOOLEAN,
    primary_payor_id                STRING,
    primary_benefit_plan_id         STRING,
    severity_of_illness_code        STRING,
    risk_of_mortality_code          STRING,
    patient_age_at_admission        INT,
    epic_index_admission_group      STRING,
    epic_readmit_group              STRING,
    epic_mortality_numerator_group  STRING,
    epic_mortality_denominator_group STRING,
    _silver_load_ts                 TIMESTAMP
)
USING DELTA
PARTITIONED BY (admit_date)
TBLPROPERTIES (
    'delta.parquet.vorder.enabled' = 'true',
    'delta.autoOptimize.optimizeWrite' = 'true',
    'delta.enableChangeDataFeed' = 'true'
);

CREATE TABLE IF NOT EXISTS silver_lakehouse.fact_readmission_link (
    index_encounter_csn                 LONG    NOT NULL,
    readmit_encounter_csn               LONG    NOT NULL,
    patient_id                          STRING,
    index_admit_datetime                TIMESTAMP,
    index_discharge_datetime            TIMESTAMP,
    readmit_admit_datetime              TIMESTAMP,
    readmit_discharge_datetime          TIMESTAMP,
    readmit_in_hours                    INT,
    readmit_in_days                     INT,
    index_discharge_disposition_code    STRING,
    index_discharge_destination_code    STRING,
    index_admit_source_code             STRING,
    index_department_id                 LONG,
    readmit_discharge_disposition_code  STRING,
    readmit_admit_source_code           STRING,
    readmit_department_id               LONG,
    _silver_load_ts                     TIMESTAMP
)
USING DELTA
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');

CREATE TABLE IF NOT EXISTS silver_lakehouse.fact_ed_encounter (
    encounter_csn                       LONG    NOT NULL,
    patient_id                          STRING,
    hospital_account_id                 LONG,
    arrival_date                        DATE,
    arrival_datetime                    TIMESTAMP,
    arrival_means_code                  STRING,
    acuity_level_code                   STRING,
    age_at_arrival_years                INT,
    age_at_arrival_months               INT,
    primary_dx_id                       LONG,
    chief_complaint_count               INT,
    ed_disposition_code                 STRING,
    ed_disposition_datetime             TIMESTAMP,
    discharge_disposition_code          STRING,
    discharge_destination_code          STRING,
    discharge_date                      DATE,
    discharge_datetime                  TIMESTAMP,
    prev_hsp_encounter_csn              LONG,
    days_since_prev_hsp_encounter       INT,
    hours_since_prev_hsp_encounter      INT,
    prev_was_inpatient_flag             STRING,
    inpatient_admission_datetime        TIMESTAMP,
    inpatient_encounter_csn             LONG,
    primary_ed_department_id            LONG,
    first_ed_attending_provider_id      STRING,
    pcp_at_encounter_provider_id        STRING,
    _silver_load_ts                     TIMESTAMP
)
USING DELTA
PARTITIONED BY (arrival_date)
TBLPROPERTIES ('delta.parquet.vorder.enabled' = 'true');
