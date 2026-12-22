---
id: MET-004
type: metric
status: active
related_metrics: []
related_predictions: ['MOD-004']
related_projects: ['PROJ-004']
code_refs:
  - hc-data/models/staging/stg_readmission_30k.sql
  - hc-data/models/marts/sv_readmission_30k_cohort.sql
---

# MET-004: Hospital 30-Day Readmission Cohort (`sv_readmission_30k_cohort`)

- **Grain:** 1 row per patient (`patient_id`, 30,000 rows)
- **Business Definitions:** `readmitted_30d` (12.25%), parsed `systolic_bp` & `diastolic_bp`, `discharge_destination`, `length_of_stay`, `medication_count`.
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
