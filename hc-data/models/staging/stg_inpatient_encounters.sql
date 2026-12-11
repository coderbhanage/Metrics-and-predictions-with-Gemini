-- Staging model for UCI Diabetes 130-US Hospitals inpatient encounters.
-- Standardizes types, normalizes gender, and maps ICD-9 diag_1 into clinical chapters.

with source as (
    select * from raw_inpatient_encounters
),

parsed as (
    select
        cast(encounter_id as bigint) as encounter_id,
        coalesce(nullif(trim(cast(race as varchar)), ''), 'Unknown') as race,
        case
            when lower(trim(cast(gender as varchar))) in ('male', 'female')
                then lower(trim(cast(gender as varchar)))
            else 'unknown'
        end as gender,
        trim(cast(age as varchar)) as age_band,
        cast(admission_type_id as integer) as admission_type_id,
        cast(admission_source_id as integer) as admission_source_id,
        cast(number_outpatient as integer) as prior_outpatient,
        cast(number_emergency as integer) as prior_emergency,
        cast(number_inpatient as integer) as prior_inpatient,
        cast(time_in_hospital as integer) as time_in_hospital,
        trim(cast(readmitted as varchar)) as readmitted_raw,
        trim(cast(diag_1 as varchar)) as diag_1_raw,
        try_cast(split_part(trim(cast(diag_1 as varchar)), '.', 1) as integer) as diag_1_num
    from source
)

select
    encounter_id,
    race,
    gender,
    age_band,
    case admission_type_id
        when 1 then 'Emergency'
        when 2 then 'Urgent'
        when 3 then 'Elective'
        when 4 then 'Newborn'
        when 7 then 'Trauma Center'
        else 'Other/Unknown'
    end as admission_type,
    case
        when admission_source_id in (1, 2, 3) then 'Physician/Clinic Referral'
        when admission_source_id = 7 then 'Emergency Room'
        when admission_source_id in (4, 5, 6, 10, 18, 22, 25, 26) then 'Transfer'
        else 'Other/Unknown'
    end as admission_source,
    case
        when diag_1_raw is null then 'Unknown'
        when left(diag_1_raw, 1) in ('V', 'E') then 'External/Supplemental'
        when diag_1_num = 250 then 'Diabetes'
        when (diag_1_num between 390 and 459) or diag_1_num = 785 then 'Circulatory'
        when (diag_1_num between 460 and 519) or diag_1_num = 786 then 'Respiratory'
        when (diag_1_num between 520 and 579) or diag_1_num = 787 then 'Digestive'
        when (diag_1_num between 580 and 629) or diag_1_num = 788 then 'Genitourinary'
        when diag_1_num between 140 and 239 then 'Neoplasms'
        when diag_1_num between 710 and 739 then 'Musculoskeletal'
        when diag_1_num between 800 and 999 then 'Injury'
        else 'Other'
    end as primary_dx_group,
    prior_outpatient,
    prior_emergency,
    prior_inpatient,
    time_in_hospital,
    (time_in_hospital >= 7) as is_prolonged_los,
    (readmitted_raw = '<30') as readmitted_30d
from parsed
where encounter_id is not null
  and time_in_hospital is not null
