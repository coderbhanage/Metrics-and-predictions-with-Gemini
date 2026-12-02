# Use Case: Inpatient Prolonged Length of Stay (PLOS)

> **Disclaimer:** Public, de-identified dataset (UCI Diabetes 130-US Hospitals). **Not for clinical use.**

## Overview
Predicts whether an inpatient hospital admission will result in a **Prolonged Length of Stay (`time_in_hospital >= 7` days)** `[ASSUMPTION A8 — class balance checked in M2]`, paired with per-encounter **TreeSHAP** explanations and governed KPI drill-downs.

## Zero-Leakage Feature Contract `[ASSUMPTION A7]`
- **Prediction time:** At admission.
- **Excluded columns:** `time_in_hospital` (creates target label), patient identifiers, and any during-stay counts (lab procedures, medications, inpatient procedures recorded after admission).

## Dataset Setup (M2)
1. Download **"Diabetes 130-US hospitals for years 1999-2008"** from the UCI Machine Learning Repository (or Kaggle mirror):
   - Files: `diabetic_data.csv` (~101,766 rows) and `IDs_mapping.csv`
2. Place both files in `use-cases/inpatient-plos/data/raw/` *(git-ignored)*.
3. Verify row count in terminal (macOS):
   ```bash
   wc -l use-cases/inpatient-plos/data/raw/diabetic_data.csv
   ```

## Engineering Decomposition (M2–M4)
- **Research notebook:** `notebooks/01_plos_eda_and_baseline.ipynb` (EDA, class balance, leakage audit, saved answers)
- **Data layer:** `hc-data/loaders/load_inpatient.py` → `stg_inpatient_encounters` → `sv_inpatient_admissions` (dbt tests)
- **ML layer:** `hc-ml/pipelines/inpatient_plos/train.py` & `score.py` → `plos_inference_results`, `plos_inference_shap`
- **Showcase UI:** `hc-web/showcase/pages/2_Inpatient_PLOS.py` (KPI drill-down, TreeSHAP chart, Gemini guardrailed chat)
