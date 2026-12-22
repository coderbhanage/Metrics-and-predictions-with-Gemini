---
id: MET-005
type: metric
status: active
related_metrics: []
related_predictions: []
related_projects: ['PROJ-005']
code_refs:
  - hc-data/models/staging/stg_hospital_ops.sql
  - hc-data/models/marts/sv_hospital_ops_visits.sql
---

# MET-005: Hospital Operations KPIs (`sv_hospital_ops_visits`)

- **Grain:** 1 row per visit (`patient_id`, 5,000 rows)
- **Business Definitions:** Hierarchical `region -> department -> visit_type -> treatment_type`, `length_of_stay_days`, `is_prolonged_los`, `treatment_cost`, `recovery_score`, `readmission_risk`, `risk_tier`.
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
