---
id: PROJ-003
type: project
status: active
related_metrics: ['MET-003']
related_predictions: ['MOD-003']
related_projects: []
code_refs:
  - use-cases/clinical-risk-shap/README.md
  - hc-data/loaders/load_clinical_risk.py
  - hc-data/models/marts/sv_clinical_risk_cohort.sql
  - hc-ml/pipelines/clinical_risk_shap/train_and_score.py
---

# PROJ-003: Clinical Risk & TreeSHAP (10k Synthetic Vitals/Sepsis)

## Overview
Kaggle uom190346a/synthetic-clinical-tabular-dataset (10,000 rows, Apache 2.0): predicts 30-day readmission (13.90%) from vitals, labs, comorbidities, and diagnoses (incl. Sepsis).

## Linked Documents
- [Architecture](architecture.md)
- [Decisions](decisions.md)
