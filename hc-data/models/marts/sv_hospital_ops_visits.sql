-- Governed semantic view for Kaggle hospital operations & LOS/cost analytics (5,000 visits).

select
    patient_id,
    visit_ts,
    visit_month,
    age_group,
    gender,
    region,
    department,
    treatment_type,
    visit_type,
    length_of_stay_days,
    is_prolonged_los,
    treatment_cost,
    recovery_score,
    readmission_risk,
    risk_tier
from {{ ref('stg_hospital_ops') }}
