# hc-web — Showcase Website & Operations Console

**Role:** Two focused Streamlit + Plotly web applications reading from `../warehouse/hc.duckdb` using short-lived read-only connections.

## Structure
- `shared/` — Short-lived DuckDB read helper (`db.py`), allow-listed tool functions (`tools.py`), and Gemini client + deterministic template fallback (`llm_client.py`).
- `showcase/` (**Website 1 — Port 8501**) — Interactive Plotly graphs per use case (`1_NSCLC_Survival.py`, `2_Inpatient_PLOS.py`), KPI drill-downs, SHAP explanations, and guardrailed plain-English Q&A.
- `ops/` (**Website 2 — Port 8502**) — Job monitoring & orchestration console reading `ops_pipeline_runs` / `ops_step_logs` and triggering `hc-orchestrator/runner.py` per use case.

## Guardrails
- Every screen displays: `"Demo with public data. Not for clinical use."`
- Read-only DuckDB queries open and close per request so orchestrator runs never hit DB locks.
- Gemini never writes SQL, never touches DuckDB directly, and never receives patient IDs; groups `< 10` are suppressed in KPI tables.
