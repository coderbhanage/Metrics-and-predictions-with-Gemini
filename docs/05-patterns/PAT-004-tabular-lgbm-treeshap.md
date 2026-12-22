---
id: PAT-004
type: pattern
status: active
related_metrics: ['MET-002', 'MET-003', 'MET-004', 'MET-006']
related_predictions: ['MOD-002', 'MOD-003', 'MOD-004', 'MOD-005']
related_projects: ['PROJ-002', 'PROJ-003', 'PROJ-004', 'PROJ-006']
code_refs:
  - hc-ml/pipelines/common_tabular_shap.py
---

# PAT-004: Shared Tabular LightGBM + TreeSHAP Batch Scoring Engine

## Why Promoted (Rule of Two)
Proven across multiple parallel use cases in this repository.

## Pattern
Reusable seeded stratified split, native categorical LightGBM training, ROC-AUC/PR-AUC logging, probability risk banding, and top-5 signed TreeSHAP extraction written to DuckDB.
