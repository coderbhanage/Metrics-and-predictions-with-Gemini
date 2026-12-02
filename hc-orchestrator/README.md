# hc-orchestrator — Lightweight Pipeline Runner & Metadata Logger

**Role:** Runs end-to-end use-case pipelines (`load → dbt build/test → train → score`) and records every run's status, timing, row counts, and logs into DuckDB (`ops_pipeline_runs`, `ops_step_logs`) for the Ops web console.

## Planned Files (M1)
- `pipelines.yml` — Declarative step definitions per use case (`nsclc_survival`, `inpatient_plos`).
- `db_ops.py` — Initializes and updates `ops_pipeline_runs` and `ops_step_logs` in `../warehouse/hc.duckdb`.
- `runner.py` — CLI entry point invoked manually or triggered from `hc-web/ops/app.py`.

## Design Note
Chosen over Airflow/Prefect for the zero-budget 14-day MVP (`D6`). Each step is an isolated command, so the same pipeline definitions can be wrapped in Prefect/Airflow later without rewriting `hc-data/` or `hc-ml/`.
