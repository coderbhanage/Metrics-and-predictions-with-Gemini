# Use Case: Clinical Risk & TreeSHAP (Vitals, Sepsis, Readmission & Mortality)

> **Disclaimer:** 100% synthetic tabular dataset (Apache 2.0, zero PII/PHI). **Not for clinical use.**

## Source
- Kaggle: `uom190346a/synthetic-clinical-tabular-dataset` (~10,000 rows)
- Raw files live in `data/raw/` *(git-ignored; fetched via `hc-data/loaders/fetch_public_datasets.py`)*.

## Purpose
Predicts 30-day readmission and/or mortality risk from clinical vitals, lab measurements, comorbidities, and diagnosis categories (`Normal`, `Pneumonia`, `Heart Failure`, `Sepsis`), paired with human-readable **TreeSHAP** explanations.

## Engineering Decomposition
- **Research notebook:** `notebooks/01_clinical_risk_eda.ipynb` (schema, null audit, class balance, saved answers)
- **Data layer:** `hc-data/loaders/load_clinical_risk.py` → `stg_clinical_risk` → `sv_clinical_risk_cohort` + `dbt` tests
- **ML layer (M3):** `hc-ml/pipelines/clinical_risk_shap/` (tree classifier + TreeSHAP)
