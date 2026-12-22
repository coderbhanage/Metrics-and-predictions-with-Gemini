---
id: MOD-003
type: prediction
status: active
related_metrics: ['MET-003']
related_predictions: []
related_projects: ['PROJ-003']
code_refs:
  - hc-ml/pipelines/common_tabular_shap.py
  - hc-ml/pipelines/clinical_risk_shap/train_and_score.py
---

# MOD-003: Clinical 30-Day Readmission Risk (LightGBM + TreeSHAP)

- **Feature & Target Contract:** Binary `readmission_30d` from vitals, labs, comorbidities, and diagnosis (`mortality` and `patient_id` excluded).
- **Outputs & Explainability:** Writes `clinical_risk_inference_results`, `clinical_risk_inference_shap` (top 5 TreeSHAP drivers), `clinical_risk_global_shap`, `clinical_risk_model_metadata`.
- **Evaluation Policy:** Report held-out test ROC-AUC and PR-AUC honestly in `*_model_metadata`; never use accuracy alone on imbalanced clinical targets.
