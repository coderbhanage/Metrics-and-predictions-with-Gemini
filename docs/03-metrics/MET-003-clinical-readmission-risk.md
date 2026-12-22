---
id: MET-003
type: metric
status: active
related_metrics: []
related_predictions: ['MOD-003']
related_projects: ['PROJ-003']
code_refs:
  - hc-data/models/staging/stg_clinical_risk.sql
  - hc-data/models/marts/sv_clinical_risk_cohort.sql
---

# MET-003: Clinical Risk Cohort (`sv_clinical_risk_cohort`)

- **Grain:** 1 row per patient (`patient_id`, 10,000 rows)
- **Business Definitions:** `readmission_30d` (13.90%), `mortality` (2.73%), `is_sepsis`, standardized vitals/labs (`bmi`, `systolic_bp`, `diastolic_bp`, `glucose`, `cholesterol`, `creatinine`).
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
