---
id: MOD-004
type: prediction
status: active
related_metrics: ['MET-004']
related_predictions: []
related_projects: ['PROJ-004']
code_refs:
  - hc-ml/pipelines/common_tabular_shap.py
  - hc-ml/pipelines/hospital_readmission_30k/train_and_score.py
---

# MOD-004: Hospital 30-Day Readmission 30k (LightGBM + TreeSHAP)

- **Feature & Target Contract:** Binary `readmitted_30d` at discharge using demographics, parsed BP (`systolic_bp`, `diastolic_bp`), cholesterol, BMI, comorbidities, `medication_count`, `length_of_stay`, `discharge_destination`.
- **Outputs & Explainability:** Writes `readmission_30k_inference_results`, `readmission_30k_inference_shap` (top 5 TreeSHAP drivers), `readmission_30k_global_shap`, `readmission_30k_model_metadata`.
- **Evaluation Policy:** Report held-out test ROC-AUC and PR-AUC honestly in `*_model_metadata`; never use accuracy alone on imbalanced clinical targets.
