-- Governed semantic cohort mart for NSCLC survival analysis.
-- Business logic (age buckets, standardized categorical fields, outcome labels) lives once here.

with staged as (
    select * from {{ ref('stg_nsclc_patients') }}
)

select
    patient_id,
    age,
    case
        when age is null then null
        when age <= 40 then '20-40'
        when age <= 60 then '40-60'
        when age <= 80 then '60-80'
        else '80+'
    end as age_bucket,
    clinical_t_stage,
    clinical_n_stage,
    clinical_m_stage,
    overall_stage,
    histology,
    gender,
    duration,
    event,
    event_label,
    is_age_missing,
    is_t_stage_missing,
    is_overall_stage_missing,
    is_histology_missing
from staged
