# Business Use Cases Registry

This folder is the **research and domain zone** of the platform. Each business use case has its own self-contained directory containing its dataset (or download instructions), exploratory/modeling Jupyter notebooks **with saved answers/outputs**, and reports.

Once a use case is validated here, its production pipeline is split cleanly into:
- `hc-data/` — ingestion loader + dbt staging/mart SQL models & tests
- `hc-ml/pipelines/<use_case>/` — reproducible preprocessing, training & batch scoring
- `hc-orchestrator/` — registered DAG step list for automated runs & monitoring
- `hc-web/showcase/pages/` — interactive Plotly graphs, KPI drill-downs & guardrailed Q&A

---

## Active Use Cases

| Use Case | Folder | Dataset | Status | Production Pipeline |
|---|---|---|---|---|
| **NSCLC Lung Cancer Survival Analysis** | [`nsclc-survival/`](nsclc-survival/) | TCIA NSCLC-Radiomics (422 patients, public) | Research complete (`.ipynb` + PDF); ready for M1 productionization | M1 (`hc-data`, `hc-ml`, `hc-web`) |
| **Inpatient Prolonged Length of Stay (PLOS)** | [`inpatient-plos/`](inpatient-plos/) | UCI Diabetes 130-US Hospitals (~101k stays, public) | Scoped; dataset download & EDA in M2 | M2–M4 (`hc-data`, `hc-ml`, `hc-web`) |

---

## Rules for Adding a New Use Case

1. Create `use-cases/<use-case-slug>/` with:
   - `README.md` — clinical/business problem, label definition, leakage rules, dataset source
   - `data/` — commit small public, de-identified CSVs (`< 5 MB`); place large files in `data/raw/` (git-ignored) with download instructions in `README.md`
   - `notebooks/` — `.ipynb` files with saved outputs/answers (never include API keys or real PHI)
   - `reports/` — PDFs, slide decks, or summary artifacts
2. Register the new use case in the table above.
3. Follow `docs/ASSUMPTIONS_AND_DECISIONS.md` before promoting into `hc-data/`, `hc-ml/`, `hc-orchestrator/`, and `hc-web/`.
