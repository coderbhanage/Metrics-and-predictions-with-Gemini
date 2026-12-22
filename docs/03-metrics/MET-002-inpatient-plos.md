---
id: MET-002
type: metric
status: active
related_metrics: []
related_predictions: ['MOD-002']
related_projects: ['PROJ-002']
code_refs:
  - hc-data/models/staging/stg_inpatient_encounters.sql
  - hc-data/models/marts/sv_inpatient_admissions.sql
---

# MET-002: Inpatient Prolonged Length of Stay (`sv_inpatient_admissions`)

- **Grain:** 1 row per encounter (`encounter_id`, 101,766 rows)
- **Business Definitions:** `is_prolonged_los = (time_in_hospital >= 7)` (20.78% verified), `readmitted_30d` (11.16%), ICD-9 `primary_dx_group`, at-admission counts only.
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
