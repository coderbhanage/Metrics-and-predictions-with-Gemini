-- Staging model for Kaggle 30k hospital readmission dataset.
-- Parses blood_pressure ('systolic/diastolic') into numeric columns and standardizes Yes/No flags.

with source as (
    select * from raw_readmission_30k
)

select
    cast(patient_id as bigint) as patient_id,
    cast(age as integer) as age,
    case
        when age < 30 then '<30'
        when age < 50 then '30-49'
        when age < 70 then '50-69'
        else '70+'
    end as age_bucket,
    lower(trim(cast(gender as varchar))) as gender,
    try_cast(split_part(trim(cast(blood_pressure as varchar)), '/', 1) as integer) as systolic_bp,
    try_cast(split_part(trim(cast(blood_pressure as varchar)), '/', 2) as integer) as diastolic_bp,
    cast(cholesterol as integer) as cholesterol,
    cast(bmi as double) as bmi,
    case when lower(trim(cast(diabetes as varchar))) = 'yes' then 1 else 0 end as has_diabetes,
    case when lower(trim(cast(hypertension as varchar))) = 'yes' then 1 else 0 end as has_hypertension,
    cast(medication_count as integer) as medication_count,
    cast(length_of_stay as integer) as length_of_stay,
    trim(cast(discharge_destination as varchar)) as discharge_destination,
    case when lower(trim(cast(readmitted_30_days as varchar))) = 'yes' then 1 else 0 end as readmitted_30d
from source
where patient_id is not null
