-- ============================================================
-- CMS 30-Day All-Cause Readmission (HRRP)
-- Target:  gold_lakehouse.gold_cms_readmission_30day
-- Dialect: Spark SQL (runs on Fabric SQL Analytics Endpoint or in notebook)
-- Source:  silver_lakehouse (UCM tables)
--
-- This is the "hdp-api style" Spark SQL script that the Gold notebook
-- calls via spark.sql(). It mirrors the denominator / numerator /
-- metric.sql pattern from hdp-api/app/sql/hospitaloperations/.
-- ============================================================

-- ============================================================
-- DENOMINATOR
-- Eligible index hospital admissions
-- ============================================================
WITH denominator AS (
    SELECT
        fa.encounter_csn            AS index_encounter_csn,
        fa.patient_id,
        fa.admit_date,
        fa.discharge_date,
        fa.length_of_stay_days,
        fa.discharge_disposition_code,
        fa.drg_id,
        fa.drg_weight,
        fa.hospital_service_code,
        fa.admit_department_id,
        fa.primary_payor_id,
        fa.patient_age_at_admission,
        fa.severity_of_illness_code,
        fa.risk_of_mortality_code,
        fa.discharge_attending_provider_id,
        fa.epic_index_admission_group
    FROM silver_lakehouse.fact_inpatient_admission fa
    WHERE
        -- Discharged in the measurement window (rolling 12 months)
        fa.discharge_date >= date_sub(current_date(), 365)
        AND fa.discharge_date < current_date()

        -- Alive at discharge
        AND fa.deceased_at_discharge_flag IS DISTINCT FROM TRUE

        -- Not against medical advice
        AND fa.left_ama_flag IS DISTINCT FROM TRUE

        -- Adult patients only
        AND fa.patient_age_at_admission >= 18

        -- Must have a completed discharge (Silver already excludes open stays)
        AND fa.discharge_date IS NOT NULL

        -- Exclude planned-transfer discharge dispositions
        AND fa.discharge_disposition_code NOT IN ('2', '20', '21')
),

-- ============================================================
-- DENOMINATOR EXCLUSION
-- Admissions where the index stay itself was a planned readmission
-- (Epic marks these in INDEX_ADMSN_DEFINITION_GRP)
-- ============================================================
denominator_exclusion AS (
    SELECT encounter_csn
    FROM silver_lakehouse.fact_inpatient_admission
    WHERE epic_index_admission_group IS NOT NULL
      AND epic_index_admission_group LIKE '%PLANNED%'
),

-- ============================================================
-- NUMERATOR
-- Unplanned readmission within 30 days after index discharge
-- Source: Epic's F_IP_READMISSION_LINK (silver.fact_readmission_link)
-- ============================================================
numerator AS (
    SELECT
        rl.index_encounter_csn,
        rl.readmit_encounter_csn,
        rl.readmit_in_days                  AS days_to_readmission,
        rl.readmit_admit_datetime
    FROM silver_lakehouse.fact_readmission_link rl
    WHERE
        rl.readmit_in_days BETWEEN 0 AND 30
        -- Exclude planned readmissions (identified by admit source)
        AND (
            rl.readmit_admit_source_code IS NULL
            OR rl.readmit_admit_source_code NOT IN ('2', '5')
        )
),

-- ============================================================
-- PATIENT DEMOGRAPHIC SNAPSHOT
-- ============================================================
patient_snap AS (
    SELECT
        patient_id,
        birth_date,
        zip_code,
        state_code,
        ethnicity_code,
        sex_code
    FROM silver_lakehouse.dim_patient
),

-- ============================================================
-- PROVIDER SNAPSHOT
-- ============================================================
provider_snap AS (
    SELECT
        provider_id,
        provider_name,
        npi             AS attending_npi,
        primary_specialty_code AS attending_specialty_code
    FROM silver_lakehouse.dim_provider
),

-- ============================================================
-- FINAL MEASURE — Patient grain
-- One row per index admission (denominator row)
-- in_numerator = True if a qualifying readmission was found within 30d
-- ============================================================
measure_result AS (
    SELECT
        'HRRP_READMISSION_30D'          AS measure_code,
        'HRRP'                          AS measure_program,
        current_date()                  AS report_run_date,

        d.index_encounter_csn,
        n.readmit_encounter_csn,
        d.patient_id,

        TRUE                            AS in_denominator,
        (n.index_encounter_csn IS NOT NULL) AS in_numerator,
        n.days_to_readmission,

        d.admit_date,
        d.discharge_date,
        d.drg_id,
        d.drg_weight,
        d.length_of_stay_days,
        d.primary_payor_id,
        d.hospital_service_code,
        d.admit_department_id,
        d.patient_age_at_admission,
        d.severity_of_illness_code,
        d.risk_of_mortality_code,
        d.discharge_disposition_code,
        d.epic_index_admission_group,

        p.birth_date,
        p.zip_code,
        p.state_code,
        p.ethnicity_code,
        p.sex_code,

        d.discharge_attending_provider_id,
        pv.provider_name                AS discharge_attending_name,
        pv.attending_specialty_code,
        pv.attending_npi,

        current_timestamp()             AS _gold_load_ts

    FROM denominator d
    LEFT JOIN denominator_exclusion dx ON d.index_encounter_csn = dx.encounter_csn
    LEFT JOIN numerator n ON d.index_encounter_csn = n.index_encounter_csn
    LEFT JOIN patient_snap p ON d.patient_id = p.patient_id
    LEFT JOIN provider_snap pv
        ON d.discharge_attending_provider_id = pv.provider_id

    -- Apply denominator exclusions
    WHERE dx.encounter_csn IS NULL
)

SELECT * FROM measure_result
ORDER BY report_run_date DESC, admit_date DESC;

-- ============================================================
-- METRIC SUMMARY (run separately or as second spark.sql call)
-- Aggregate rate — used by hdp-api dashboard endpoint
-- ============================================================
/*
SELECT
    measure_code,
    report_run_date,
    hospital_service_code,
    admit_department_id,
    discharge_attending_provider_id,
    primary_payor_id,
    COUNT(index_encounter_csn)                          AS denominator,
    SUM(CAST(in_numerator AS INT))                      AS numerator,
    ROUND(
        SUM(CAST(in_numerator AS INT)) * 100.0
        / NULLIF(COUNT(index_encounter_csn), 0),
        2
    )                                                   AS readmission_rate_pct,
    AVG(length_of_stay_days)                            AS avg_los_days
FROM gold_lakehouse.gold_cms_readmission_30day
WHERE report_run_date = current_date()
GROUP BY ALL
ORDER BY readmission_rate_pct DESC;
*/
