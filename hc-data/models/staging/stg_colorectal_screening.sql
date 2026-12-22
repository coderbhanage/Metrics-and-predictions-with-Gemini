-- Staging model for experimental synthetic colorectal cancer screening cohort (5,000 rows).

with source as (
    select * from raw_colorectal_screening
)

select
    cast(patient_id as bigint) as patient_id,
    cast(age as integer) as age,
    case
        when age < 45 then '35-44'
        when age < 55 then '45-54'
        when age < 65 then '55-64'
        when age < 75 then '65-74'
        else '75+'
    end as age_bucket,
    lower(trim(cast(sex as varchar))) as sex,
    cast(bmi as double) as bmi,
    cast(smoking_pack_years as double) as smoking_pack_years,
    cast(family_history_crc as integer) as family_history_crc,
    cast(polyp_history as integer) as polyp_history,
    cast(ibd_history as integer) as ibd_history,
    cast(fit_positive as integer) as fit_positive,
    cast(hemoglobin_g_dl as double) as hemoglobin_g_dl,
    cast(cea_ng_ml as double) as cea_ng_ml,
    cast(rectal_bleeding as integer) as rectal_bleeding,
    cast(unexplained_weight_loss as integer) as unexplained_weight_loss,
    cast(colorectal_cancer_flag as integer) as colorectal_cancer_flag,
    cast(is_synthetic as boolean) as is_synthetic
from source
where patient_id is not null
