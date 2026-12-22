---
id: PROJ-002
type: project
status: active
related_metrics: ['MET-002']
related_predictions: ['MOD-002']
related_projects: []
code_refs:
  - use-cases/inpatient-plos/README.md
  - hc-data/loaders/load_inpatient.py
  - hc-data/models/marts/sv_inpatient_admissions.sql
  - hc-ml/pipelines/inpatient_plos/train_and_score.py
---

# PROJ-002: Inpatient Prolonged Length of Stay (UCI Diabetes)

## Overview
UCI Diabetes 130-US Hospitals (101,766 stays): predicts Prolonged Length of Stay (>= 7 days, 20.78% positive) strictly at admission with LightGBM + TreeSHAP.

## Linked Documents
- [Architecture](architecture.md)
- [Decisions](decisions.md)
