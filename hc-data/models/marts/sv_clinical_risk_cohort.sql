-- Governed semantic view for Kaggle synthetic clinical tabular cohort (10,000 patients).

select
    patient_id,
    age,
    age_bucket,
    sex,
    bmi,
    systolic_bp,
    diastolic_bp,
    glucose,
    cholesterol,
    creatinine,
    has_diabetes,
    has_hypertension,
    diagnosis,
    is_sepsis,
    readmission_30d,
    mortality
from {{ ref('stg_clinical_risk') }}
