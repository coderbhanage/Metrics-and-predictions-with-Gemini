# hc-ml — Batch ML Training, Survival Analysis & Explainability

**Role:** Reads governed `sv_*` marts from `../warehouse/hc.duckdb`, trains reproducible models with zero data leakage, and writes pre-computed prediction and explanation tables back to DuckDB.

## Structure
- `pipelines/nsclc_survival/` — Seeded 80/20 split, train-only imputation, Kaplan-Meier, Cox PH (+ Schoenfeld diagnostic), and parametric AFT models (M1).
- `pipelines/inpatient_plos/` — At-admission tree classifier + TreeSHAP top-5 driver batch scoring (M3).

## Rules
- Never read raw CSVs directly; always consume governed `sv_*` tables produced by `hc-data/`.
- Fit all preprocessing/imputation strictly on training splits.
- Report evaluation metrics honestly (C-index / AIC for survival; ROC-AUC / PR-AUC for PLOS).
