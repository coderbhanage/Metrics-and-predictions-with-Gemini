---
id: MOD-002
type: prediction
status: active
related_metrics: ['MET-002']
related_predictions: []
related_projects: ['PROJ-002']
code_refs:
  - hc-ml/pipelines/common_tabular_shap.py
  - hc-ml/pipelines/inpatient_plos/train_and_score.py
---

# MOD-002: Inpatient PLOS Classifier (LightGBM + TreeSHAP)

- **Feature & Target Contract:** Binary `is_prolonged_los` (`time_in_hospital >= 7`) using strictly at-admission features (`age_band`, `race`, `gender`, `admission_type`, `admission_source`, `primary_dx_group`, `prior_outpatient`, `prior_emergency`, `prior_inpatient`).
- **Outputs & Explainability:** Writes `plos_inference_results`, `plos_inference_shap` (top 5 signed TreeSHAP drivers), `plos_global_shap`, `plos_model_metadata`.
- **Evaluation Policy:** Report held-out test ROC-AUC and PR-AUC honestly in `*_model_metadata`; never use accuracy alone on imbalanced clinical targets.
