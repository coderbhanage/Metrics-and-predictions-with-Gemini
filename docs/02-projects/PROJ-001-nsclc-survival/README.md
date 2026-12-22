---
id: PROJ-001
type: project
status: production
related_metrics: ['MET-001']
related_predictions: ['MOD-001']
related_projects: []
code_refs:
  - use-cases/nsclc-survival/README.md
  - hc-data/loaders/load_nsclc.py
  - hc-data/models/marts/sv_nsclc_cohort.sql
  - hc-ml/pipelines/nsclc_survival/score.py
  - hc-web/showcase/pages/1_NSCLC_Survival.py
---

# PROJ-001: NSCLC Lung Cancer Survival Analysis

## Overview
TCIA NSCLC-Radiomics (422 patients): Kaplan-Meier curves, Cox proportional hazards, and parametric AFT survival quantiles.

## Linked Documents
- [Architecture](architecture.md)
- [Decisions](decisions.md)
