---
id: MET-001
type: metric
status: production
related_metrics: []
related_predictions: ['MOD-001']
related_projects: ['PROJ-001']
code_refs:
  - hc-data/models/staging/stg_nsclc_patients.sql
  - hc-data/models/marts/sv_nsclc_cohort.sql
---

# MET-001: NSCLC Survival Cohort (`sv_nsclc_cohort`)

- **Grain:** 1 row per patient (`patient_id`, 422 rows)
- **Business Definitions:** Death event rate (`event=1`), median follow-up days (`duration`), missingness flags, `age_bucket`.
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
