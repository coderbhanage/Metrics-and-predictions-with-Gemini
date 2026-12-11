-- Governed semantic view for UCI Diabetes inpatient admissions (Prolonged Length of Stay).
-- Excludes during-stay and discharge columns per at-admission leakage contract (A7).

select
    encounter_id,
    race,
    gender,
    age_band,
    admission_type,
    admission_source,
    primary_dx_group,
    prior_outpatient,
    prior_emergency,
    prior_inpatient,
    (prior_outpatient + prior_emergency + prior_inpatient) as total_prior_visits,
    time_in_hospital,
    is_prolonged_los,
    readmitted_30d
from {{ ref('stg_inpatient_encounters') }}
