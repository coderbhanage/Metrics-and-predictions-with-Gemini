-- Staging model for Kaggle synthetic clinical tabular dataset (10,000 rows).

with source as (
    select * from raw_clinical_risk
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
    lower(trim(cast(sex as varchar))) as sex,
    cast(bmi as double) as bmi,
    cast(systolic_bp as double) as systolic_bp,
    cast(diastolic_bp as double) as diastolic_bp,
    cast(glucose as double) as glucose,
    cast(cholesterol as double) as cholesterol,
    cast(creatinine as double) as creatinine,
    cast(diabetes as integer) as has_diabetes,
    cast(hypertension as integer) as has_hypertension,
    trim(cast(diagnosis as varchar)) as diagnosis,
    (trim(cast(diagnosis as varchar)) = 'Sepsis') as is_sepsis,
    cast(readmission_30d as integer) as readmission_30d,
    cast(mortality as integer) as mortality
from source
where patient_id is not null
