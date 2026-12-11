# Use Case: Hospital 30-Day Readmission Prediction (30k Scale)

> **Disclaimer:** Synthetic hospital readmission dataset (zero PII/PHI). **Not for clinical use.**

## Source
- Kaggle: `siddharth0935/hospital-readmission-predictionsynthetic-dataset` (~30,000 rows)
- Raw files live in `data/raw/` *(git-ignored; fetched via `hc-data/loaders/fetch_public_datasets.py`)*.

## Purpose
Dedicated 30-day unplanned hospital readmission risk modeling at 30,000-row scale, cleanly separated from `clinical-risk-shap` and `inpatient-plos` so each dataset's schema, class balance, and feature importance can be evaluated independently.

## Engineering Decomposition
- **Research notebook:** `notebooks/01_readmission_30k_eda.ipynb` (schema, null audit, class balance, saved answers)
- **Data layer:** `hc-data/loaders/load_readmission_30k.py` → `stg_readmission_30k` → `sv_readmission_30k_cohort` + `dbt` tests
- **ML layer (M3):** `hc-ml/pipelines/hospital_readmission_30k/` (tree classifier + TreeSHAP)
