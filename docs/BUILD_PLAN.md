# Build Plan & Milestone Gates

> **Target:** 14-day, zero-budget local MVP on macOS (`[ESTIMATE, ranges not promises]`).  
> **Rule:** Never start the next milestone until the current milestone's `"Done when"` check passes and is merged via PR.

---

## Milestone Roadmap

| Milestone | Days | Focus | Gate ("Done when") | Status |
|---|---|---|---|---|
| **M0** | 1–2 | Repo structure, `.gitignore`, NSCLC migration, `gh` CLI, governance docs | Clean two-zone layout merged to `main`; `gh` installed; Python verified | **Done** (`089f154`) |
| **M1** | 2–4 | **NSCLC End-to-End Slice** (`load_nsclc.py` → `dbt` mart → `nsclc_survival` ML pipeline → `hc-orchestrator` → Showcase & Ops web apps) | `runner.py` logs `SUCCESS` in `ops_pipeline_runs`; all 12 DuckDB tables/views populated (422 raw/stg/mart rows); both Streamlit apps render with zero errors | **Done** |
| **M2** | 5–6 | **PLOS Data Layer** (download UCI Diabetes ~101k rows, EDA `.ipynb` with answers, `load_inpatient.py`, `sv_inpatient_admissions` dbt mart + tests) | Raw count = staging count; `dbt build` tests pass; class balance & leakage exclusions documented | Next |
| **M3** | 7–8 | **PLOS ML + TreeSHAP** (`hc-ml/pipelines/inpatient_plos/train.py` & `score.py`) | Honest test AUC logged; `plos_inference_results` (1 row/encounter) & `plos_inference_shap` (top 5 drivers) verified in DuckDB | Pending |
| **M4** | 9–11 | **PLOS Showcase + Guardrailed Gemini Chat** (KPI drill-down, TreeSHAP chart, allow-listed `tools.py` + `< 10` suppression + Gemini/template fallback) | All 3 PLOS views work in Showcase; `inpatient_plos` runs end-to-end from Ops console; LLM guardrails verified | Pending |
| **M5** | 12 | **Hardening & Tests** (automated guardrail tests, empty/loading/error states, DB lock checks) | `pytest` suite passes cleanly; fallback mode works without API key | Pending |
| **M6** | 13–14 | **Final Docs, Demo Script & Optional Deploy** | End-to-end demo script runs cleanly from scratch; READMEs updated | Pending |

---

## M1 Verified Results (`[FACT]`)

- **Python & Packages:** Python `3.13.1`, `duckdb 2.0.1`, `dbt-core 1.12.7`, `dbt-duckdb 1.11.1`, `lifelines 0.30.3`, `scikit-learn 1.9.1`, `streamlit 1.68.0`, `plotly 7.2.0`.
- **Orchestrator End-to-End Run (`nsclc_survival`):** 3/3 steps `SUCCESS` in `32.85s` (`Load raw NSCLC CSV` → `Build & test dbt semantic mart` → `Train & score survival models`).
- **Row Counts Verified:** `raw_nsclc_patients = 422`, `stg_nsclc_patients = 422`, `sv_nsclc_cohort = 422`, `nsclc_predictions = 85` (test split), `nsclc_km_curves = 2,279`, `nsclc_cox_summary = 18`, `nsclc_aft_comparison = 3`.
- **Model Metrics Logged:** Cox Train C-index `0.593`, Cox Test C-index `0.551`, Best AFT (`Lognormal`) Test C-index `0.531`.
- **Web Apps Verified:** `hc-web/showcase/app.py`, `hc-web/showcase/pages/1_NSCLC_Survival.py`, and `hc-web/ops/app.py` all passed Streamlit `AppTest` smoke tests with zero exceptions and verified `< 10` small-group suppression.
