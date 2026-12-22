---
id: PROJ-006
type: project
status: active
related_metrics: ['MET-006']
related_predictions: ['MOD-005']
related_projects: []
code_refs:
  - use-cases/colorectal-cancer-likelihood/README.md
  - hc-data/loaders/load_colorectal_synthetic.py
  - hc-data/models/marts/sv_colorectal_screening.sql
  - hc-ml/pipelines/colorectal_cancer/train_and_score.py
---

# PROJ-006: Likelihood of Colorectal Cancer (Experimental Synthetic Tabular)

## Overview
Experimental 5,000-row synthetic colorectal screening cohort (skipping 25,000 LC25000 histopathology JPEGs per D9) modeled with LightGBM + TreeSHAP; rectify when real tabular screening data is supplied.

## Linked Documents
- [Architecture](architecture.md)
- [Decisions](decisions.md)
