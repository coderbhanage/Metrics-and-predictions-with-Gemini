---
id: MOD-001
type: prediction
status: production
related_metrics: ['MET-001']
related_predictions: []
related_projects: ['PROJ-001']
code_refs:
  - hc-ml/pipelines/nsclc_survival/preprocess.py
  - hc-ml/pipelines/nsclc_survival/train.py
  - hc-ml/pipelines/nsclc_survival/score.py
---

# MOD-001: NSCLC Survival Models (KM + Cox PH + Lognormal AFT)

- **Feature & Target Contract:** Duration (days) + death indicator (`event`), seeded 80/20 split, train-only median/mode imputation.
- **Outputs & Explainability:** Cox Test C-index `0.551`, Best AFT (`Lognormal`) Test C-index `0.531`; outputs hazard ratios, KM curves, and 25th/50th/75th percentile survival days.
- **Evaluation Policy:** Report held-out test ROC-AUC and PR-AUC honestly in `*_model_metadata`; never use accuracy alone on imbalanced clinical targets.
