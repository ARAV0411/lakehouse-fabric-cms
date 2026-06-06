# Available Dashboards

## Table of Contents

- [metricslibrary Table](#metricslibrary-table)
- [Ambulatory Operations](#ambulatory-operations)
- [Charges and Payments](#charges-and-payments)
- [External Claims](#external-claims)
- [Financial Dashboard](#financial-dashboard)
- [Hospital Operations](#hospital-operations)
- [Medications and Pharmacy](#medications-and-pharmacy)
- [Orders and Results](#orders-and-results)
- [Revenue Cycle](#revenue-cycle)

---

## metricslibrary Table

### What is this table?

`metricslibrary` is the **central metrics registry** for all CMS healthcare dashboards. It acts as a single source of truth that defines every KPI and metric surfaced across all dashboards — including what the metric means, how it is calculated, where the data comes from, and how often it is refreshed.

It is used to:
- Document and govern metrics definitions across all dashboards
- Ensure consistent calculation logic and terminology across teams
- Provide data lineage by linking each metric to its source system
- Support dashboard builders and analysts when implementing or validating metrics

### DDL

```sql
CREATE TABLE metricslibrary (
    dashboardname       VARCHAR(255) NOT NULL,   -- Dashboard this metric belongs to
    metricname          VARCHAR(500) NOT NULL,   -- Display name of the metric
    metricdescription   TEXT,                    -- Business definition of the metric
    calculationformulae TEXT,                    -- Formula or logic used to compute the metric
    datasource          VARCHAR(255),            -- Source system (e.g. HDP/EMR System, External Claims File)
    updatefrequency     VARCHAR(50),             -- How often the metric is refreshed (e.g. Daily, Monthly, 10 days)
    datatype            VARCHAR(50),             -- Data type of the metric value (e.g. Decimal, Percent, Integer, List)
    uom                 VARCHAR(100)             -- Unit of measure (e.g. Currency, Days, Percentage, Units)
);
```

### Column Reference

| Column | Type | Description |
|---|---|---|
| `dashboardname` | VARCHAR(255) | Name of the dashboard this metric belongs to |
| `metricname` | VARCHAR(500) | Display name shown on the dashboard |
| `metricdescription` | TEXT | Business definition explaining what the metric measures |
| `calculationformulae` | TEXT | Formula, logic, or SQL-level description of how the metric is computed |
| `datasource` | VARCHAR(255) | Source system feeding this metric (HDP/EMR System or External Claims File) |
| `updatefrequency` | VARCHAR(50) | Refresh cadence: `Daily`, `Monthly`, or `10 days` |
| `datatype` | VARCHAR(50) | Value type: `Decimal`, `Number`, `Percent`, `Integer`, `String`, `List`, `Days` |
| `uom` | VARCHAR(100) | Unit of measure: `Currency`, `Days`, `Percentage`, `Units`, `Count`, `PMPY`, `Per 1000 members`, `Years` |

### Data Sources

| Source | Description |
|---|---|
| `HDP (EMR System)` | Hospital Data Platform / Electronic Medical Records system. Primary source for clinical and operational metrics. |
| `External Claims File` | Monthly claims files received from external payers. Used for reimbursement, denial, and AR metrics. |

---

## Ambulatory Operations

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Tracks the operational and financial performance of ambulatory (outpatient) care services including scheduling, patient volume, revenue, and provider productivity.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Adjustment Work RVU | The sum of all RVUs (including work, practice expense, and malpractice) associated with the services provided. | Sum of Adjusted RVUs for all services provided, considering factors like site of service or use of equipment. | Decimal | Currency |
| Appointment Cancellation Rate | Monitors the rate at which appointments are canceled by either the patient or the provider. | (Number of Canceled Appointments / Total Scheduled Appointments) x 100 | Percent | Units |
| Appointment Lead Time | The difference between the date an appointment is created and the actual date of the appointment. | Average Time from Appointment Create Date to Appointment Date | Decimal | Days |
| Appointment No-Show Rate | Indicates the percentage of patients who fail to show up for scheduled appointments, impacting resource utilization. | (Number of Missed Appointments / Total Scheduled Appointments) x 100 | Percent | Units |
| Average Charge Lag | The average time between the date of service and the date the charge is entered into the billing system. | (Sum of all days from service to charge entry for all visits) / Total number of visits | Decimal | Units |
| Average Charges/Visit | Average charges per visit, indicating the billing amount per patient encounter. | Total charges / Total number of visits | Decimal | Currency |
| Average Revenue per Patient | Provides insight into the revenue generated on average from each patient, helping to gauge profitability. | Total Revenue / Total Number of Patients | Decimal | Currency |
| Average Visit Length | Tracks the average duration of patient visits, helping to assess efficiency and time management. | Total Minutes of Patient Visits / Number of Visits | Decimal | Units |
| Charges/Work RVU | The average charge per work RVU, indicating how much is billed per unit of work. | Total Charges / Total Work RVUs | Decimal | Currency |
| Clinical Documentation Timeliness Rate (%) | Measures the timeliness of clinical documentation, crucial for accurate and efficient care coordination. | (Number of Clinical Entries Documented within 72 Hours of Encounter / Total Clinical Entries) x 100 | Percent | Units |
| Established Patient Visits | Counts the number of visits from patients who have previously been seen by the provider. | Total number of visits from returning patients | Number | Units |
| Follow-up Appointment Compliance Rate | Measures how well patients comply with recommended follow-up care, an indicator of ongoing patient engagement and treatment efficacy. | (Number of Patients appointments scheduled for Follow-up / Number of Patients Advised to Follow-up) x 100 | Number | Units |
| Gross Collection Ratio | Measures the effectiveness of the practice in collecting billed amounts. | (Total Payments Received / Total Charges Billed) x 100 | Decimal | Currency |
| Hospital Outpatient Revenue as a Percentage of Total Revenue | Hospital Outpatient Revenue / Total Revenue represented as a percentage. | Total Hospital Outpatient Revenue / Total Revenue * 100 | Percent | Units |
| New Patient Visits | Tracks the number of visits from patients who are seeing the provider for the first time. | Total number of first-time patient appointments | Number | Units |
| New Patient Visits (Returning after 2 years) | Tracks the number of visits from patients who are seeing the provider (returning after 2 years). | Total number of returning patients in the 2 year period | Number | Units |
| Patient Retention Rate | Indicates the percentage of patients who return for care, a key metric of patient satisfaction and engagement. | (Number of Returning Patients / Total Number of Patients Last Year) x 100 | Percent | Units |
| Payment/Work RVU | The average payment received per work RVU. | Total Payments Received / Total Work RVUs | Decimal | Currency |
| Payor Mix | Analyzes the diversity and reliability of revenue sources, impacting financial risk and strategy. | Percentage of Revenue from Different Payors (e.g., private insurance, Medicare, Medicaid, out-of-pocket) | Percent | Units |
| Percentage of Electronic Prescriptions | Tracks the adoption and utilization of electronic prescribing systems. | (Number of Prescriptions Sent Electronically / Total Number of Prescriptions Written) x 100 | Percent | Units |
| Referral Rate | Measures the effectiveness of the referral process and subsequent patient follow-through. | (Number of Referrals Resulting in Scheduled Appointments / Total Number of Appointments) x 100 | Percent | Units |
| Revenue by Service Line | Helps identify which services are most profitable and which may require strategic changes. | Total Revenue Generated by Each Service Line | Decimal | Currency |
| Revenue per Visit | Assesses the financial performance per patient visit, helping to analyze profitability. | Total Revenue / Total Number of Visits | Decimal | Currency |
| Third Appointment Available Time | A metric used to assess access to care, measured as the time until the third next available appointment for new patients. | Number of days until the third next available appointment slot for new patients | Number | Days |
| Total Ambulatory Revenue | Sum of the total dollar amount received for all ambulatory encounter types. | Total Revenue Generated by Ambulatory Services | Decimal | Currency |
| Total Appointments | The total number of appointments scheduled within a given period, including both new and follow-up visits. | Sum of all scheduled appointments (new and established) | Number | Units |
| Total Billable Office Visits | Measures the total number of office visits that are billable within a given period. | Sum of all visits that have been coded for billing | Number | Units |
| Total Outpatient Revenue (Hospital-Based and Ambulatory) | Sum of the total dollar amount received for all outpatient encounter types. | Total Revenue Generated by Outpatient Services | Decimal | Currency |
| Total Outpatient Revenue (Hospital-Based and Ambulatory) as a percentage of Total Revenue | Sum of the total dollar amount received for all outpatient encounter types based on the Total Hospital Revenue. | Total Outpatient Revenue / Total Revenue represented as a percentage | Percent | Units |
| Total Patient Volume | Measures the total number of patient visits, helping to gauge clinic activity and capacity. | Total Number of Patient Visits per Time Period (e.g., daily, weekly) | Number | Units |
| Total Work RVUs (Relative Value Unit) | Measures the value of the physician's work involved in treating patients, which is used for reimbursement calculations. | Sum of the RVUs for all services provided, based on the RVU value assigned to each CPT code performed | Decimal | Units |
| Unbilled Visits | The number of visits for which billing has not yet been submitted to insurance or patients. | Total number of completed visits minus the number of visits already billed | Number | Units |

---

## Charges and Payments

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Tracks all charge, payment, and adjustment activity across the hospital — broken down by location, division, cost center, department, physician, and care location.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Billing Lag (days) | The average time from service date to claim billing date. | Billing Lag = Claim Date – Date of Service | Days | Units |
| Charge Lag (Late Charges) (days) | The average time from service date to charge posted date. | Charge Lag = Date of charges posted – Date of Service | Days | Units |
| Credit Balance ($) | Credit balance where the payments and adjustments exceed the charges for services provided. | Credit Balance = Total Payments + Adjustments − Total Charges | Decimal | Currency |
| Gross Collection Rate (%) | Total payment received against the charges billed. | (Total payments received / Total Gross Charges) * 100% | Percent | Units |
| Late Charges as a % of total charges (Percentage) | This ratio helps in assessing the impact of late charges on the overall billing. | (Total Late Charges / Total Charges) * 100 | Percent | Units |
| Net Collection Rate (%) | Total payment received from what is owed by insurance companies/payers. | (Total payments received / Total Collectable Charges) * 100% | Percent | Units |
| Net Collections Ratio (NCR) (%) | A percentage showing how much was collected vs. how much should have been collected. | NCR = (Payments – Refunds) / (Charges – Contractual Adjustments) | Percent | Units |
| POS Collection Amount | Total Payments collected at Point of Service (POS). | Sum of Total POS Payment | Decimal | Currency |
| Total Adjustments ($) | Sum of all adjustments from all sources. | Sum of all Adjustments = Contractual Adjustments + Charity Care Adjustments + Bad Debt Write-offs + Other Adjustments | Decimal | Currency |
| Total Charges ($) | Charge amounts for the top five services ranked and compared to billed and collected amounts, by location, division, cost center, department, physician, care location. | Sum of all initial charges generated for services provided (Total of all itemized charges listed for services) | Decimal | Currency |
| Total Payments ($) | Total payments by location, division, cost center, department, physician, care location. | Sum of all payments = Insurance Payments + Patient Payments + Government and Other Third-Party Payments + Other Receipts | Decimal | Currency |

---

## External Claims

**Data Source:** External Claims File | **Update Frequency:** Monthly

Monitors claims submitted to external payers — tracking denial rates, rejections, reimbursements, and accounts receivable from insurance companies and patients.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Accounts Receivable ($) (Insurance Payments and Patient Balances excluding Charity Care, Self-Pay Balances, Third-Party Liability) | Measures the total billing amount generated by the hospital, serving as a gross indicator of potential revenue. | Total outstanding amounts owed to the hospital by patients and insurance companies. Claims still outstanding (partial payments or zero payments). | Decimal | Currency |
| Claim Appeal Rate (%) | Any claims denied can be appealed in hopes of overturning the decision. This monitors the appeal rate. | (Number of claims appealed / Total number of denied claims) * 100% | Percent | Units |
| Claim Denial Rate (%) | Percentage of Claims denied by Payor; Claim denials by Code (Top-10). | (Total Rejected Claims / Total Claims Submitted) * 100 | Percent | Units |
| Claims rejection by Payor (Number) | Percentage of Claims rejected by Payor. | Total Rejected Claims: The number of claims that have been rejected upon initial submission due to errors or missing information. | Percent | Units |
| First Pass Payment Ratio (FPPR) | The percentage of claims that are paid the first time without any intervention. | Number of claims paid without any touch / Total number of claims submitted | Percent | Units |
| Initial Denial Percentage (%) | The number of denials received from the overall claims submitted to the insurance. | Number of denials received for the first time / Total number of claims submitted | Percent | Units |
| Number of Processed Claims | No. of Claims paid per payor, by Rendering Physician (NPI ID). | Count of all claims processed during a specific period | Number | Units |
| Total Reimbursement ($) | Total Reimbursement by Payor, Billing Provider, Department, Service Line. | Sum of all payments received from payors (Partial or Full Payment) | Currency | Units |

---

## Financial Dashboard

**Data Source:** HDP (EMR System) | **Update Frequency:** Every 10 days

Population health and actuarial metrics for health plan members — covering covered expenses, pharmacy costs, utilization rates, and member demographics.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Admissions per 1000 members | Number of hospital admissions per 1000 members. | (Total admissions / Total members) * 1000 | Decimal | Per 1000 members |
| All members expenses PMPM | Per member per month expenses for all members. | Total expenses for all members / Total member months | Decimal | Currency |
| All members expenses PMPM (Pharmacy) | Per member per month expenses for all members on pharmacy. | Total pharmacy expenses for all members / Total member months | Decimal | Currency |
| Average CE per HCC | Average covered expenses per high-cost claimant. | Total covered expenses for high-cost claimants / Number of high-cost claimants | Decimal | Currency |
| Average length of stay | Average duration of inpatient stay. | Total bed days / Total admissions | Decimal | Days |
| Average Member Age | The average age of all enrolled members. | Sum of ages of all members / Total number of members | Decimal | Years |
| Bed days per 1000 | Number of hospital bed days used per 1000 members. | (Total bed days / Total members) * 1000 | Decimal | Per 1000 members |
| Bed days per 1000 members | Number of hospital bed days used per 1000 members. | (Total bed days / Total members) * 1000 | Decimal | Per 1000 members |
| CE PMPM | Covered expenses per member per month. | Total covered expenses / Total member months | Decimal | Currency |
| CE per admissions | Covered expenses per admission. | Total covered expenses for admissions / Total admissions | Decimal | Currency |
| CE per bed days | Covered expenses per bed day. | Total covered expenses for bed days / Total bed days | Decimal | Currency |
| CE per ER visit | Covered expenses per emergency room visit. | Total covered expenses for ER visits / Total ER visits | Decimal | Currency |
| CE per urgent care visit | Covered expenses per urgent care visit. | Total covered expenses for urgent care visits / Total urgent care visits | Decimal | Currency |
| Claimants per 1000 members | Number of members who filed claims per 1000 members. | (Number of claimants / Total number of members) * 1000 | Decimal | Per 1000 members |
| Claims per 1000 members | Number of claims per 1000 members. | (Total claims / Total members) * 1000 | Decimal | Per 1000 members |
| Covered expenses for Outpatient/Ambulatory surgery | Total covered expenses for outpatient and ambulatory surgeries. | Sum of all covered expenses for outpatient/ambulatory surgeries | Decimal | Currency |
| Enrolled Members | Total number of members enrolled in the healthcare plan. | Count of active members | Integer | Count |
| ER visits per 1000 members | Number of emergency room visits per 1000 members. | (Total ER visits / Total members) * 1000 | Decimal | Per 1000 members |
| HCC per 1000 | High-cost claimants per 1000 members. | (Number of high-cost claimants / Total members) * 1000 | Decimal | Per 1000 members |
| HCC% of Total Payments | Percentage of total payments attributed to high-cost claimants. | (Total covered expenses for high-cost claimants / Total covered expenses) * 100 | Decimal | Percentage (%) |
| High Cost Claimants | Number of high-cost claimants. | Count of members with high-cost claims | Integer | Count |
| High-Cost member expense PMPM | Per member per month expenses for high-cost members. | Total expenses for high-cost members / High-cost member months | Decimal | Currency |
| High-Cost member expense PMPM (Pharmacy) | Per member per month pharmacy expenses for high-cost members. | Total pharmacy expenses for high-cost members / High-cost member months | Decimal | Currency |
| Inpatient CE per admission | Covered expenses per inpatient admission. | Total inpatient covered expenses / Total admissions | Decimal | Currency |
| Inpatient CE per day | Covered expenses per inpatient day. | Total inpatient covered expenses / Total inpatient days | Decimal | Currency |
| Inpatient covered expenses PMPM | Per member per month expenses for inpatient services. | Total inpatient expenses / Total member months | Decimal | Currency |
| Long term care covered expenses PMPM | Per member per month expenses for long-term care services. | Total long-term care expenses / Total member months | Decimal | Currency |
| Medical Claim expenses by year and category of Procedure or Revenue Code and Code | Total medical claim expenses categorized by year, procedure, or revenue code. | Sum of all medical claim expenses by year and category of procedure or revenue code | Decimal | Currency |
| Medical Covered expenses | Total expenses covered for medical services. | Sum of all medical covered expenses | Decimal | Currency |
| Medical expenses from All claims by year, Diagnosis categories | Total medical expenses from all claims categorized by diagnosis for each year. | Sum of all medical expenses for each diagnosis category by year | Decimal | Currency |
| Member Age Range | The range of ages among enrolled members. | — | String | Years |
| Monthly Member count | Number of members enrolled each month. | Count of active members for each month | Integer | Count |
| Non High Cost member expenses PMPM | Per member per month expenses for non-high-cost members. | Total expenses for non-high-cost members / Non-high-cost member months | Decimal | Currency |
| Non High Cost member expenses PMPM (Pharmacy) | Per member per month pharmacy expenses for non-high-cost members. | Total pharmacy expenses for non-high-cost members / Non-high-cost member months | Decimal | Currency |
| Other covered expenses PMPM | Per member per month expenses for other covered services. | Total other covered expenses / Total member months | Decimal | Currency |
| Outpatient surgeries CE PMPM | Covered expenses for outpatient surgeries per member per month. | Total covered expenses for outpatient surgeries / Total member months | Decimal | Currency |
| Outpatient surgeries per 1000 members | Number of outpatient surgeries per 1000 members. | (Total outpatient surgeries / Total members) * 1000 | Decimal | Per 1000 members |
| Patient Covered expense PMPM | Covered expenses for patient care per member per month. | Total patient covered expenses / Total member months | Decimal | Currency |
| Pharmacy Claims expenses by year, class of drug and NDC Codes | Total pharmacy claims expenses categorized by year, class of drug, and NDC codes. | Sum of all pharmacy claims expenses by year, class of drug, and NDC codes | Decimal | Currency |
| Pharmacy Covered expenses PMPM | Per member per month pharmacy expenses. | Total pharmacy covered expenses / Total member months | Decimal | Currency |
| Primary Physician per 1000 members | Number of primary physician visits per 1000 members. | (Total primary physician visits / Total members) * 1000 | Decimal | Per 1000 members |
| Primary Physician PMPY | Primary physician visits per member per year. | Total primary physician visits / Total members | Decimal | PMPY |
| Top 10 diagnosis categories with medical expenses | The top 10 diagnosis categories with the highest medical expenses. | Identify the top 10 diagnosis categories with the highest total medical expenses | List | Currency |
| Top 10 diagnosis with medical expense | The top 10 diagnoses with the highest medical expenses. | Identify the top 10 diagnoses with the highest total medical expenses | List | Currency |
| Top 10 drug class with medical expense | The top 10 drug classes with the highest medical expenses. | Identify the top 10 drug classes with the highest total medical expenses | List | Currency |
| Top 10 drug name categories with pharmacy expenses | The top 10 drug name categories with the highest pharmacy expenses. | Identify the top 10 drug name categories with the highest total pharmacy expenses | List | Currency |
| Top 10 procedures with medical expenses | The top 10 procedures with the highest medical expenses. | Identify the top 10 procedures with the highest total medical expenses | List | Currency |
| Top 10 revenue codes with medical expenses | The top 10 revenue codes with the highest medical expenses. | Identify the top 10 revenue codes with the highest total medical expenses | List | Currency |
| Urgent Care visits per 1000 members | Number of urgent care visits per 1000 members. | (Total urgent care visits / Total members) * 1000 | Decimal | Per 1000 members |

---

## Hospital Operations

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Core inpatient and facility-level operational metrics covering admissions, discharges, length of stay, surgical volumes, and patient census.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| 30 Day Readmission rates | The percentage of patients who are readmitted to the hospital within 30 days of discharge. | (Count of patients readmitted within 30 days of discharge / Total number of discharges) * 100 | Percent | Percentage |
| Average LOS | The average number of days patients spent in the hospital for all care settings (Outpatient, Inpatient, Emergency, Others). | Total patient days / Total number of discharges | Decimal | Days |
| Geometric LOS | The average length of stay for patients, adjusted to mitigate the impact of outliers. | The geometric mean of length of stay for all discharges, calculated to normalize the distribution | Decimal | Days |
| GMLOS Observation Patients | The average length of stay for patients in observation status adjusted to mitigate the impact of outliers. | The geometric mean of length of stay for all observation patients, calculated to normalize the distribution | Decimal | Days |
| Total Deliveries | The number of childbirths that occurred in the hospital. | Count of childbirths in the hospital | Number | Units |
| Total ED Visits | The total number of visits to the Emergency Department over a specified period. | Total number of patient visits to the Emergency Department | Number | Units |
| Total Encounters | The count of all encounters for the reporting period from all care settings. | The count of all encounters based on all patient classes | Number | Units |
| Total Endoscopy Procedures | The total number of endoscopic procedures performed. | Count of endoscopic procedures performed | Number | Units |
| Total Inpatient Admissions | The total number of patients admitted to inpatient care. | Count of admissions from inpatient services (Medical-Surgical Unit, General Medical, Oncology, etc.) | Number | Units |
| Total Inpatient Discharges | The total number of patients discharged from inpatient care. | Count of discharges from inpatient services (Medical-Surgical Unit, General Medical, Oncology, etc.) | Number | Units |
| Total Inpatient Surgeries | The total number of surgeries performed on patients admitted to the hospital. | Count of all inpatient surgeries performed | Number | Units |
| Total Observation Patients Discharges | The number of patients discharged from observation status in the hospital. | Count of discharges from an observation unit | Number | Units |
| Total Observations | The total instances of patients placed under observation status rather than being formally admitted or discharged. | Count of patients in observation status | Number | Units |
| Total Outpatient Surgeries | The number of surgeries performed on patients not admitted to the hospital. | Count of all outpatient surgeries performed without the need for admission | Number | Units |
| Total Patient Days | The cumulative number of days spent in the hospital by all Inpatients during a specific time frame. | Sum of all days spent by all inpatients in the hospital | Number | Days |
| Total Unique Patients | The total number of distinct patients treated by the hospital within a specific timeframe. | Count of distinct patients treated in a given period | Number | Units |

---

## Medications and Pharmacy

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Tracks medication ordering, dispensing, and refill activity across all patient-care settings.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Medications Dispensed | Count of medications dispensed from all patient-care settings. | Total number of medications dispensed from all patient settings | Decimal | Units |
| Medications Ordered | Count of medications ordered, indicating demand for treatments and medications. | Total number of medications ordered | Decimal | Units |
| Medications Refilled | Count of medications that have been refilled from all patient-care settings. | Total number of medication refill dispenses from all patient settings | Decimal | Units |

---

## Orders and Results

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Monitors the volume, turnaround time, completion, and quality of medical orders and diagnostic results across the healthcare facility.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Duplicate Order Rate | Identifies the percentage of orders that are duplicates, which can indicate issues in order communication or system errors. | (No. of Duplicate Orders / Total no. of Orders) * 100 | Decimal | Percentage |
| Order Cancellation Rate | Tracks the percentage of orders canceled before completion, which can indicate issues in order management or patient compliance. | Order Cancellation Rate = No. of Orders Cancelled / Total No. of Orders | Decimal | Percentage |
| Order Completion Rate | Indicates the proportion of orders completed within a specified timeframe, serving as a measure of process efficacy and reliability. | Order Completion Rate = No. of Orders completed / Total No. of Orders | Decimal | Percentage |
| Order Turnaround Time | Calculates the average time taken from the placement of an order to its completion, offering insights into the process efficiency of healthcare delivery. | Avg Time = Sum (datetime completed − datetime order time) / Total No. of Orders | Decimal | Units |
| Order Volume | Measures the total number of medical orders placed within a specific timeframe to assess healthcare facility usage and capacity. | Sum total of all orders placed by ordering providers in the reporting period | Decimal | Units |
| Pending Order Volume | Counts all orders that have not yet been completed, providing insight into the workflow backlog and operational delays. | No. of Orders with a Status of "Pending" at the time of reporting | Decimal | Percentage |
| Result Pending Rate | Calculates the percentage of diagnostic results that are still pending compared to the total number of results expected. | (Number of Pending Results / Total Number of Results) × 100 | Decimal | Percentage |
| Result Turnaround Time | Measures the average time taken from the completion of an order to the reporting of its results. | Avg Time = Sum (datetime completed − datetime resulted) / Total No. of Orders | Decimal | Units |
| Result Volume | Counts the total number of results reported within a specific timeframe. | Sum of Total Number of Results Generated | Decimal | Units |
| Stat Order Rate | Provides the percentage of orders marked as urgent ("stat"), shedding light on the operational demands for immediate response and care delivery. | (Number of stat orders / Total number of orders placed) * 100 | Decimal | Percentage |

---

## Revenue Cycle

**Data Source:** HDP (EMR System) | **Update Frequency:** Daily

Financial and billing metrics that measure the end-to-end revenue cycle — from charge capture and billing efficiency to collections, write-offs, and accounts receivable.

| Metric Name | Description | Calculation Formula | Data Type | UOM |
|---|---|---|---|---|
| Average Daily Revenue | Total revenue over a certain time period by the number of days in that period. Monthly, Quarterly, Yearly payments from patient care and Insurance revenue of Out of Pocket patient payments. | Total revenue for a set period / Number of days in the period | Number | Days |
| Days discharge not final coded (DNFC) | Delay in coding can delay billing and revenue recognition, affecting cash flow. | (Total $ of all discharges not yet completely coded / Average Daily Revenue); Average Daily Revenue = Total revenue / No. of days in the period | Number | Days |
| Days in Accounts Receivable | Measures the average time it takes to collect payment after a service is rendered, directly impacting cash flow. | (Total Accounts Receivable Balance / Total Daily Charges) * Number of Days in Period | Number | Days |
| Days in total discharged not submitted to payer (DNSP) | Reflects efficiency in submitting claims to payers, affecting revenue cycle speed. | (Total $ of all discharges not yet submitted to the payer / Average Daily Revenue); Average Daily Revenue = Total revenue / No. of days in the period | Number | Days |
| Days in total discharges not final billed (DNFB or DNFB) | Indicates efficiency in billing processes and affects how quickly revenue can be recognized. | Total $ of all discharges not yet finally billed / Average Daily Revenue; Average Daily Revenue = Total revenue / No. of days in the period | Number | Days |
| Hospital Inpatient Revenue as a % of Total Revenue | This metric shows the proportion of the hospital's total revenue that comes from inpatient services. | (Total Inpatient Revenue / Total Revenue) * 100 | Decimal | Currency |
| Hospital Outpatient Revenue as a % of Total Revenue | The percentage of total revenue attributed to outpatient services within the hospital. | (Total Hospital Outpatient Revenue / Total Revenue) * 100 | Decimal | Currency |
| Late Charges as a % of total charges | This ratio helps in assessing the impact of late charges on the overall billing. | (Total Late Charges / Total Charges) * 100 | Percent | Units |
| Reimbursement from Health Plans | The total amount reimbursed to the hospital by each health insurance plan. | Total dollar amount reimbursed by each health insurance plan | Decimal | Currency |
| Sum of Total Write Offs | The total dollar value of debts or charges that the hospital has decided cannot be collected and must be written off. | Total dollar value of all write-offs, including charity care and other adjustments | Number | Currency |
| Total Ambulatory Revenue (Hospital based and Ambulatory) | The combined revenue from all outpatient services, both those provided within the hospital and at ambulatory care centers. | Sum of outpatient revenue, both hospital-based and ambulatory | Decimal | Currency |
| Total Ambulatory Revenue (Hospital based and Ambulatory) as a % of Total Revenue | This ratio compares the total outpatient revenue to the hospital's overall revenue. | (Total Outpatient Revenue / Total Revenue) * 100 | Decimal | Currency |
| Total amount of Bad Debt | Indicates the amount of revenue considered uncollectible, affecting overall financial health. | Sum of all debt deemed uncollectible | Number | Currency |
| Total Charges | The gross charges before any adjustments, representing the total billed amount for services provided by the hospital. | Total dollar value of services billed | Decimal | Currency |
| Total Dollars in Account Receivable | The total amount of money owed to the hospital for services provided but not yet paid, crucial for cash flow analysis. | Sum of all outstanding amounts owed to the hospital by payers and patients | Number | Currency |
| Total Hospital Account underpaid | Quantifies the shortfall in payments from insurance companies compared to the billed amounts. | Total dollar value of all accounts paid less than the billed amount (Total Accounts partially paid) | Number | Currency |
| Total Hospital Outpatient Revenue (Patient Care Services and Insurance Payments) | All revenue generated from outpatient services provided within the hospital setting, such as emergency services, day surgeries, and routine check-ups. | Revenue generated from outpatient services provided by the hospital | Decimal | Currency |
| Total Inpatient Revenue (Patient Care Services and Insurance Payments) | Revenue derived from patients who are admitted to the hospital for overnight stays or longer, covering all services and treatments provided during their stay. | Revenue generated from inpatient services | Decimal | Currency |
| Total Late Charges | Charges added to bills after the initial billing cycle, usually due to delayed processing or additional services. | Dollar value of charges added after the initial bill was issued | Decimal | Currency |
| Total Revenue (Patient Care Services and Insurance Payments) | The aggregate amount of money generated by the hospital from all sources, including patient care services and other operations. | Sum of all revenue from patient care services and other sources | Decimal | Currency |
