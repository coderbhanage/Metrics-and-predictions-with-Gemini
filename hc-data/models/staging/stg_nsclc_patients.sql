-- Staging model for TCIA NSCLC-Radiomics patients.
-- Standardizes names, numeric casts, missing-value flags, and filters rows without survival outcomes.

with source as (
    select * from raw_nsclc_patients
),

cleaned as (
    select
        trim(cast("PatientID" as varchar)) as patient_id,
        try_cast("age" as double) as age,
        try_cast("clinical.T.Stage" as integer) as clinical_t_stage,
        try_cast("Clinical.N.Stage" as integer) as clinical_n_stage,
        try_cast("Clinical.M.Stage" as integer) as clinical_m_stage,
        nullif(trim(cast("Overall.Stage" as varchar)), '') as overall_stage,
        nullif(trim(cast("Histology" as varchar)), '') as histology,
        lower(nullif(trim(cast("gender" as varchar)), '')) as gender,
        try_cast("Survival.time" as double) as duration,
        try_cast("deadstatus.event" as integer) as event
    from source
)

select
    patient_id,
    age,
    clinical_t_stage,
    clinical_n_stage,
    clinical_m_stage,
    overall_stage,
    histology,
    gender,
    duration,
    event,
    case
        when event = 1 then 'Death'
        when event = 0 then 'Right-censored'
        else 'Unknown'
    end as event_label,
    (age is null) as is_age_missing,
    (clinical_t_stage is null) as is_t_stage_missing,
    (overall_stage is null) as is_overall_stage_missing,
    (histology is null) as is_histology_missing
from cleaned
where duration is not null
  and event is not null
