-- Governed semantic view for Kaggle 30k hospital readmission cohort.

select
    patient_id,
    age,
    age_bucket,
    gender,
    systolic_bp,
    diastolic_bp,
    cholesterol,
    bmi,
    has_diabetes,
    has_hypertension,
    medication_count,
    length_of_stay,
    discharge_destination,
    readmitted_30d
from {{ ref('stg_readmission_30k') }}
