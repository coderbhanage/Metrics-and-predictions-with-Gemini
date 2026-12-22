# Build Plan & Milestone Gates

> **Target:** 14-day, zero-budget local MVP on macOS (`[ESTIMATE, ranges not promises]`).  
> **Rule:** Never start the next milestone until the current milestone's `"Done when"` check passes and is merged via PR.

---

## Milestone Roadmap

| Milestone | Days | Focus | Gate ("Done when") | Status |
|---|---|---|---|---|
| **M0** | 1–2 | Repo structure, `.gitignore`, NSCLC migration, `gh` CLI, governance docs | Clean two-zone layout merged to `main`; `gh` installed; Python verified | **Done** (`089f154`) |
| **M1** | 2–4 | **NSCLC End-to-End Slice** (`load_nsclc.py` → `dbt` mart → `nsclc_survival` ML pipeline → `hc-orchestrator` → Showcase & Ops web apps) | `runner.py` logs `SUCCESS` in `ops_pipeline_runs`; all 12 DuckDB tables/views populated (422 raw/stg/mart rows); both Streamlit apps render with zero errors | **Done** |
| **M2** | 5–6 | **Multi-Use-Case Data Layer & Executed EDA Notebooks** (UCI Diabetes `inpatient-plos`, Kaggle `clinical-risk-shap` 10k, `hospital-readmission-30k`, `hospital-ops-analytics` 5k + `dbt` semantic marts & schema tests) | All 4 raw = staging = mart row counts match; all `dbt build` tests pass; 4 executed `.ipynb` notebooks saved with outputs; all 5 use cases active in Ops orchestrator | **Done** |
| **M3** | 7–8 | **Knowledge Base + Experimental Colorectal Use Case + LightGBM/TreeSHAP + Static Metadata Website** (`hc-ml/pipelines/{inpatient_plos, clinical_risk_shap, hospital_readmission_30k, colorectal_cancer}`, `docs/00-index..05-patterns`, `hc-web/metadata-site/index.html`) | All 4 tabular LightGBM + TreeSHAP pipelines `SUCCESS` via orchestrator; honest ROC-AUC/PR-AUC logged; static Metadata & Lineage portal built (43 tables, 499 columns, 23 KB docs) | **Done** |
| **M4** | 9–11 | **Showcase Expansion + Guardrailed Gemini Chat** (KPI drill-down, TreeSHAP bar charts for PLOS/Readmission/Colorectal, allow-listed `tools.py` + `< 10` suppression + Gemini/template fallback) | All tabular & survival views work in Showcase; guardrails verified | Next |
| **M5** | 12 | **Hardening & Tests** (automated guardrail tests, empty/loading/error states, DB lock checks) | `pytest` suite passes cleanly; fallback mode works without API key | Pending |
| **M6** | 13–14 | **Final Docs, Demo Script & Optional Deploy** | End-to-end demo script runs cleanly from scratch; READMEs updated | Pending |

---

## M1 Verified Results (`[FACT]`)

- **Python & Packages:** Python `3.13.1`, `duckdb 2.0.1`, `dbt-core 1.12.7`, `dbt-duckdb 1.11.1`, `lifelines 0.30.3`, `scikit-learn 1.9.1`, `streamlit 1.68.0`, `plotly 7.2.0`.
- **Orchestrator End-to-End Run (`nsclc_survival`):** 3/3 steps `SUCCESS` in `32.85s` (`Load raw NSCLC CSV` → `Build & test dbt semantic mart` → `Train & score survival models`).
- **Row Counts Verified:** `raw_nsclc_patients = 422`, `stg_nsclc_patients = 422`, `sv_nsclc_cohort = 422`, `nsclc_predictions = 85` (test split), `nsclc_km_curves = 2,279`, `nsclc_cox_summary = 18`, `nsclc_aft_comparison = 3`.
- **Model Metrics Logged:** Cox Train C-index `0.593`, Cox Test C-index `0.551`, Best AFT (`Lognormal`) Test C-index `0.531`.
- **Web Apps Verified:** `hc-web/showcase/app.py`, `hc-web/showcase/pages/1_NSCLC_Survival.py`, and `hc-web/ops/app.py` all passed Streamlit `AppTest` smoke tests with zero exceptions and verified `< 10` small-group suppression.
