-- Staging model for Kaggle hospital operations & LOS/cost analytics dataset (5,000 visits).

with source as (
    select * from raw_hospital_ops
)

select
    cast(patient_id as bigint) as patient_id,
    try_cast(visit_date as timestamp) as visit_ts,
    strftime(try_cast(visit_date as timestamp), '%Y-%m') as visit_month,
    trim(cast(age_group as varchar)) as age_group,
    lower(trim(cast(gender as varchar))) as gender,
    trim(cast(region as varchar)) as region,
    trim(cast(department as varchar)) as department,
    trim(cast(treatment_type as varchar)) as treatment_type,
    trim(cast(visit_type as varchar)) as visit_type,
    cast(length_of_stay_days as double) as length_of_stay_days,
    (cast(length_of_stay_days as double) >= 7.0) as is_prolonged_los,
    cast(treatment_cost as double) as treatment_cost,
    cast(recovery_score as double) as recovery_score,
    cast(readmission_risk as double) as readmission_risk,
    case
        when cast(readmission_risk as double) >= 0.45 then 'High'
        when cast(readmission_risk as double) >= 0.25 then 'Medium'
        else 'Low'
    end as risk_tier
from source
where patient_id is not null
