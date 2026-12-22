---
id: PROJ-004
type: project
status: active
related_metrics: ['MET-004']
related_predictions: ['MOD-004']
related_projects: []
code_refs:
  - use-cases/hospital-readmission-30k/README.md
  - hc-data/loaders/load_readmission_30k.py
  - hc-data/models/marts/sv_readmission_30k_cohort.sql
  - hc-ml/pipelines/hospital_readmission_30k/train_and_score.py
---

# PROJ-004: Hospital 30-Day Readmission (30k Scale)

## Overview
Kaggle siddharth0935/hospital-readmission-predictionsynthetic-dataset (30,000 rows): at-discharge 30-day readmission prediction (12.25% positive) with LightGBM + TreeSHAP.

## Linked Documents
- [Architecture](architecture.md)
- [Decisions](decisions.md)
