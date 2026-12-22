---
id: MET-006
type: metric
status: active
related_metrics: []
related_predictions: ['MOD-005']
related_projects: ['PROJ-006']
code_refs:
  - hc-data/models/staging/stg_colorectal_screening.sql
  - hc-data/models/marts/sv_colorectal_screening.sql
---

# MET-006: Colorectal Cancer Screening Cohort (`sv_colorectal_screening`, Experimental Synthetic)

- **Grain:** 1 row per screening patient (`patient_id`, 5,000 synthetic rows)
- **Business Definitions:** `colorectal_cancer_flag` (binary), `fit_positive`, `cea_ng_ml`, `hemoglobin_g_dl`, `polyp_history`, `family_history_crc`, `age_bucket`, `is_synthetic=true`.
- **Governance:** Verified via `dbt build` tests in `hc-data/models/marts/schema.yml`; groups `< 10` suppressed in UI/LLM tool queries.
