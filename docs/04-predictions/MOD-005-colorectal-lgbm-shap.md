---
id: MOD-005
type: prediction
status: active
related_metrics: ['MET-006']
related_predictions: []
related_projects: ['PROJ-006']
code_refs:
  - hc-ml/pipelines/common_tabular_shap.py
  - hc-ml/pipelines/colorectal_cancer/train_and_score.py
---

# MOD-005: Colorectal Cancer Likelihood Classifier (LightGBM + TreeSHAP, Experimental Synthetic)

- **Feature & Target Contract:** Binary `colorectal_cancer_flag` on experimental 5,000-row synthetic screening cohort (`age`, `sex`, `bmi`, `smoking_pack_years`, `family_history_crc`, `polyp_history`, `fit_positive`, `hemoglobin_g_dl`, `cea_ng_ml`, `rectal_bleeding`, `unexplained_weight_loss`, `ibd_history`).
- **Outputs & Explainability:** Experimental synthetic benchmark; writes `colorectal_inference_results`, `colorectal_inference_shap`, `colorectal_global_shap`, `colorectal_model_metadata`. Replace when real data is provided.
- **Evaluation Policy:** Report held-out test ROC-AUC and PR-AUC honestly in `*_model_metadata`; never use accuracy alone on imbalanced clinical targets.
