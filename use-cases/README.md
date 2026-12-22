# Business Use Cases Registry

This folder is the **research and domain zone** of the platform. Each business use case lives in its own self-contained folder with its data (or download instructions), Jupyter notebooks **with saved answers/outputs**, and reports.

Once validated here, each use case's production pipeline is split cleanly across:
- `hc-data/` — ingestion loader + dbt staging/mart SQL models & tests
- `hc-ml/pipelines/<use_case>/` — reproducible preprocessing, training & batch scoring
- `hc-orchestrator/` — registered DAG step list for automated runs & monitoring
- `hc-web/showcase/pages/` — interactive Plotly graphs, KPI drill-downs & guardrailed Q&A

---

## Active & Scoped Use Cases

| Use Case | Folder | Dataset Source | Status | Production Layer |
|---|---|---|---|---|
| **NSCLC Lung Cancer Survival** | [`nsclc-survival/`](nsclc-survival/) | TCIA NSCLC-Radiomics (422 patients) | **Live (M1)** | `hc-data`, `hc-ml`, `hc-orchestrator`, `hc-web` |
| **Inpatient Prolonged Length of Stay (PLOS)** | [`inpatient-plos/`](inpatient-plos/) | UCI Diabetes 130-US Hospitals (~101k stays) | **Building (M2)** | `hc-data` (M2), `hc-ml` + SHAP (M3), `hc-web` (M4) |
| **Clinical Risk & TreeSHAP (Vitals/Sepsis/Readmission)** | [`clinical-risk-shap/`](clinical-risk-shap/) | Kaggle `uom190346a/synthetic-clinical-tabular-dataset` (10k rows, Apache 2.0) | **Building (M2)** | `hc-data` (M2), `hc-ml` + SHAP (M3), `hc-web` (M4) |
| **Hospital 30-Day Readmission (30k Scale)** | [`hospital-readmission-30k/`](hospital-readmission-30k/) | Kaggle `siddharth0935/hospital-readmission-predictionsynthetic-dataset` (30k rows) | **Building (M2)** | `hc-data` (M2), `hc-ml` + SHAP (M3), `hc-web` (M4) |
| **Hospital Ops & LOS/Cost Analytics** | [`hospital-ops-analytics/`](hospital-ops-analytics/) | Kaggle `abbas829/healthcare-patient-analytics-dataset` (~93 KB, CC BY-SA 4.0) | **Active (M2)** | `hc-data` (KPIs) + Metadata Portal |
| **Likelihood of Colorectal Cancer *(Experimental)*** | [`colorectal-cancer-likelihood/`](colorectal-cancer-likelihood/) | Synthetic tabular screening cohort (5,000 rows, `seed=42`, per `D9`) | **Active (M3)** | `hc-data`, `hc-ml` (LightGBM + TreeSHAP), `hc-orchestrator` |
| **Global Oncology Clinical Trials (2020–2024)** | [`oncology-clinical-trials/`](oncology-clinical-trials/) | Kaggle `abdurrahmanhakanacar/global-oncology-clinical-trials-2020-2024` (10k+ trials) | Scoped (M5) | Oncology KPIs + Showcase |
| **Clinical NLP NER (Diseases & Treatments)** | [`clinical-nlp-ner/`](clinical-nlp-ner/) | Kaggle `marusagar/identifying-entities-in-healthcare-data-f1-93` (CRF NER) | Scoped (M5) | CPU CRF Pipeline + Span UI |

---

## Rules for Adding a New Use Case

1. Create `use-cases/<use-case-slug>/` with `README.md`, `data/` (small public CSVs `< 5 MB`) or `data/raw/` (git-ignored for larger datasets), `notebooks/` (`.ipynb` with saved outputs/answers), and `reports/`.
2. Never include real PHI or API keys in datasets or notebook outputs.
3. Document label definitions, leakage exclusions, and verified row counts before promoting to `hc-data/`, `hc-ml/`, `hc-orchestrator/`, and `hc-web/`.
