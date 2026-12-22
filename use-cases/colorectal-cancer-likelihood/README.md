# Use Case: Likelihood of Colorectal Cancer *(Experimental Synthetic Tabular)*

> **EXPERIMENTAL & SYNTHETIC DATA DISCLAIMER:** Per Decision `D9`, we intentionally skipped downloading the ~1–2 GB LC25000 histopathology image dataset (25,000 JPEGs from `abdallahwagih/lung-colon-cancer-cnn-98-6`). Instead, this use case generates a **5,000-row experimental synthetic tabular screening dataset** (`seed=42`, `is_synthetic = true`) using standard published colorectal screening risk factors so it integrates immediately with our **DuckDB + dbt + LightGBM + TreeSHAP** pipeline. **Not real patient data — not for clinical use — rectify with a real/curated tabular dataset when available.**

## Synthetic Feature Contract (Rectify as Needed)
| Column | Type | Plain-Language Meaning |
|---|---|---|
| `patient_id` | int | Synthetic patient ID (excluded from ML features) |
| `age` | int | Screening age (35–85) |
| `sex` | string | `female` / `male` |
| `bmi` | float | Body Mass Index (`kg/m^2`) |
| `smoking_pack_years` | float | Cumulative cigarette exposure (pack-years) |
| `family_history_crc` | int (0/1) | First-degree family history of colorectal cancer |
| `polyp_history` | int (0/1) | Prior adenomatous polyp detected |
| `ibd_history` | int (0/1) | History of inflammatory bowel disease |
| `fit_positive` | int (0/1) | Positive fecal immunochemical test (FIT) |
| `hemoglobin_g_dl` | float | Blood hemoglobin level (`g/dL`; lower suggests anemia) |
| `cea_ng_ml` | float | Carcinoembryonic antigen marker (`ng/mL`) |
| `rectal_bleeding` | int (0/1) | Reported lower GI bleeding symptom |
| `unexplained_weight_loss` | int (0/1) | Reported unexplained weight loss |
| `colorectal_cancer_flag` | int (0/1) | **Target label** (synthetic outcome from calibrated logistic risk model) |

## Engineering Decomposition
- **Data loader:** `hc-data/loaders/load_colorectal_synthetic.py` → `raw_colorectal_screening`
- **dbt models & tests:** `stg_colorectal_screening.sql` → `sv_colorectal_screening.sql`
- **ML + TreeSHAP:** `hc-ml/pipelines/colorectal_cancer/train_and_score.py`
- **KB Links:** `PROJ-006`, `MET-006`, `MOD-005`
