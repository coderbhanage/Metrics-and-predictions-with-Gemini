-- Governed semantic view for experimental synthetic colorectal cancer likelihood screening (MET-006).

select
    patient_id,
    age,
    age_bucket,
    sex,
    bmi,
    smoking_pack_years,
    family_history_crc,
    polyp_history,
    ibd_history,
    fit_positive,
    hemoglobin_g_dl,
    (hemoglobin_g_dl < 12.0) as has_anemia_flag,
    cea_ng_ml,
    (cea_ng_ml > 5.0) as has_elevated_cea,
    rectal_bleeding,
    unexplained_weight_loss,
    colorectal_cancer_flag,
    is_synthetic
from {{ ref('stg_colorectal_screening') }}
