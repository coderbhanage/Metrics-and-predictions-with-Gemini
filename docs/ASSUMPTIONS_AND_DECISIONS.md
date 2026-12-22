# Assumptions, Decisions & Working Rules

> **Status:** M0 initialized | **Not for clinical use.** Public, de-identified datasets only.

---

## 1. Non-Negotiable Working Rules

1. **No assumptions presented as facts:** Tag uncertain items as `[FACT]`, `[INFERENCE]`, `[ASSUMPTION]`, or `[UNKNOWN]`.
2. **No invention:** Do not fabricate package versions, commands, APIs, or metrics; verify locally or in official docs.
3. **Plain language first:** Explain every technical/domain term when first introduced.
4. **Action-oriented steps with verification:** Every milestone step defines exact commands, expected results, verification checks, and failure fixes.
5. **Gate-by-gate progress:** Verify each milestone's `"Done when"` criterion and merge via PR before moving to the next milestone.
6. **Simplest solution that meets the requirement:** Avoid paid/heavy infrastructure (Snowflake billing, Spark/Ray, Airflow servers, React rewrites) during the local 14-day MVP.

---

## 2. Engineering, Data & Safety Guardrails

- **Privacy:** Zero real PHI. Only public, de-identified datasets (`TCIA NSCLC-Radiomics`, `UCI Diabetes 130-US Hospitals`). Every UI screen displays `"Demo with public data. Not for clinical use."`
- **Zero data leakage:**
  - `nsclc-survival`: Imputation values (median/mode) are fit strictly on training rows after the seeded 80/20 stratified split.
  - `inpatient-plos`: Prediction time is **at admission** (`A7`). Exclude `time_in_hospital` (defines label) and all during-stay lab/medication counts; drop patient IDs.
- **LLM guardrails:** Gemini never writes or runs SQL, never connects to DuckDB, and never sees patient IDs. It can only call allow-listed Python tool functions (`hc-web/shared/tools.py`) using parameterized SQL.
- **Small-group suppression:** Aggregate KPI/drill-down outputs suppress groups smaller than **10** records `[PROPOSAL]`.
- **DuckDB concurrency:** All web reads use short-lived `with duckdb.connect(..., read_only=True)` context managers so orchestrator writes do not hit database locks.
- **Fallback mode:** If Gemini free-tier limits or data-use terms block LLM calls, the UI falls back to deterministic template summaries.
- **Git & secrets:** Work on `feature/<topic>` branches and merge to `main` via PR. Never commit `.env`, `.venv/`, `warehouse/*.duckdb`, or `data/raw/`.

---

## 3. Decision Log

| ID | Decision | Rationale | Approved By | Date |
|---|---|---|---|---|
| **D1** | 14-day MVP, zero budget, public de-identified data, step-by-step beginner workflow | Matches constraints and avoids scope creep | User | 2026-12-01 |
| **D2** | **DuckDB + `dbt-core` (`dbt-duckdb`)** instead of Snowflake + dbt Cloud | Free, single local file, same SQL/dbt governance concepts without trial expiration | User | 2026-12-02 |
| **D3** | **PLOS (`>= 7` days, UCI Diabetes dataset)** as tabular ML + TreeSHAP use case | Dataset directly supports stay length; matches semantic view `sv_inpatient_admissions` | User | 2026-12-01 |
| **D4** | **Single GitHub repo** (`Metrics-and-predictions-with-Gemini`) + **`gh` CLI** installed | Easier branching/PRs than 3 separate repos while keeping strict folder isolation | User | 2026-12-01 |
| **D5** | **Two-zone layout:** `use-cases/` (research data + `.ipynb` with answers + reports) separated from production layers (`hc-data`, `hc-ml`, `hc-orchestrator`, `hc-web`) | Cleanly scales to new business use cases without mixing exploratory notebooks and production code | User | 2026-12-02 |
| **D6** | **Two Streamlit + Plotly web apps** (`hc-web/showcase` + `hc-web/ops`) + **lightweight Python/DuckDB orchestrator** (`hc-orchestrator`); build `nsclc-survival` end-to-end in M1, then `inpatient-plos` in M2–M4 | Zero budget, pure Python, avoids Airflow/React overhead; NSCLC code/data already exist so M1 proves the entire multi-use-case platform early | User | 2026-12-02 |
| **D7** | **Keep UCI Diabetes (`inpatient-plos`) AND add both Kaggle readmission datasets cleanly as separate `use-cases/` folders** (`clinical-risk-shap/` + `hospital-readmission-30k/`), plus register `hospital-ops-analytics/`, `oncology-clinical-trials/`, and `clinical-nlp-ner/` | Preserves clean domain isolation across all datasets so each has its own data, `.ipynb` answers, dbt mart, and ML pipeline without schema collisions | User | 2026-12-10 |
| **D8** | **LightGBM + `shap.TreeExplainer` (`PAT-004`)** as the shared tabular ML & explainability engine for M3 | Fast on Apple Silicon (`libomp`), native TreeSHAP support, consistent output schema (`*_inference_results`, `*_inference_shap`, `*_global_shap`, `*_model_metadata`) | User | 2026-12-22 |
| **D9** | **Skip 25,000 LC25000 histopathology JPEGs (~1–2 GB); model Colorectal Cancer Likelihood (`PROJ-006`) on an experimental 5,000-row synthetic tabular screening cohort** | Avoids heavy image storage/CNN overhead during experimental phase; clearly stamped `is_synthetic=true` for rectification when real data arrives | User | 2026-12-22 |
| **D10** | **Cross-linked Knowledge Base (`docs/00-index..05-patterns`) + Static Metadata & Lineage Website (`hc-web/metadata-site/index.html`)** | Enforces governed documentation (`PROJ-`, `MET-`, `MOD-`, `PAT-`, `IDEA-`) and auto-generates a zero-server browsable catalog of all DuckDB tables, columns, relations, dbt tests, and live model metrics | User | 2026-12-22 |

---

## 4. Assumption Register

| ID | Assumption | Risk | Status |
|---|---|---|---|
| **A1** | Public, de-identified data only; zero real PHI | Low | Active |
| **A2** | Batch scoring/pre-computation is acceptable (no real-time inference required for MVP) | Low | Active |
| **A3** | LLM calls only allow-listed tool functions and never receives patient IDs or raw rows | Low | Active |
| **A4** | Intended use is demo/portfolio/research with an always-visible non-clinical disclaimer banner | Low | Active |
| **A5** | Small-group suppression threshold is `< 10` records for KPI/drill-down tables | Low | Active (confirm if domain requires different cutoff) |
| **A7** | For `inpatient-plos`, prediction time is **at admission**; during-stay columns are excluded | Medium | Active (verified in M2) |
| **A8** | For `inpatient-plos`, "prolonged stay" = `time_in_hospital >= 7` days (class balance checked in M2) | Medium | Active (verify in M2) |
| **A9** | Gemini API free tier is available and terms fit public de-identified summaries; otherwise use template fallback | Medium | Verify in M4 |
| **A10** | Local macOS execution first; optional free cloud hosting only after M5 passes | Low | Active |
| **A11** | Python packages (`duckdb`, `dbt-duckdb`, `lifelines`, `scikit-learn`, `xgboost`/`lightgbm`, `shap`, `streamlit`, `plotly`) install cleanly on this Mac's Python version | Medium | Verify in M1 |
