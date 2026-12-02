# Use Case: NSCLC Lung Cancer Survival Analysis

> **Disclaimer:** Public research dataset (TCIA NSCLC-Radiomics). Exploratory only — **not for clinical use**.

## Overview
Evaluates patient survival duration and clinical risk factors for Non-Small Cell Lung Cancer (NSCLC) using Kaplan-Meier survival curves, log-rank tests, Cox proportional-hazards models, and parametric Accelerated Failure Time (AFT) models (Lognormal, Log-logistic, Weibull).

## Contents
- `data/NSCLC Radiomics Lung1.clinical-version3-Oct 2019.csv` — 422 patients, 10 attributes (`PatientID`, `age`, `clinical.T.Stage`, `Clinical.N.Stage`, `Clinical.M.Stage`, `Overall.Stage`, `Histology`, `gender`, `Survival.time`, `deadstatus.event`)
- `notebooks/NSCLC_Survival_Analysis.ipynb` — Full Python EDA, imputation, KM, Cox PH, and AFT analysis with saved answers/outputs
- `reports/NSCLC_Survival_Analysis_Report.pdf` — Original study report

## Engineering Decomposition (M1)
| Notebook Section | Production Target |
|---|---|
| Cell 3 (CSV load & 10-column schema check) | `hc-data/loaders/load_nsclc.py` → `raw_nsclc_patients` |
| Cell 9 (column renames, casting, `age_bucket`) | `hc-data/models/staging/stg_nsclc_patients.sql` + `marts/sv_nsclc_cohort.sql` |
| Cell 9 (seeded 80/20 stratified split, train-only median/mode imputation) | `hc-ml/pipelines/nsclc_survival/preprocess.py` |
| Cells 11, 13, 14, 16, 17 (KM, Cox PH, AFT training & scoring) | `hc-ml/pipelines/nsclc_survival/train.py` & `score.py` → DuckDB tables |
| Cells 5, 7, 11, 13, 16 (visualizations) | `hc-web/showcase/pages/1_NSCLC_Survival.py` (interactive Plotly) |
