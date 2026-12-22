---
id: PROJ-005-ARCH
type: project
status: active
related_metrics: ['MET-005']
related_predictions: []
related_projects: [PROJ-005]
code_refs:
  - use-cases/hospital-ops-analytics/README.md
  - hc-data/loaders/load_hospital_ops.py
  - hc-data/models/marts/sv_hospital_ops_visits.sql
---

# PROJ-005 Architecture

```text
use-cases/ (research + .ipynb)
   -> hc-data/ (loader -> stg_* view -> sv_* mart + dbt tests in warehouse/hc.duckdb)
   -> hc-ml/ (batch training + scoring + explainability -> DuckDB inference tables)
   -> hc-orchestrator/ (YAML DAG -> ops_pipeline_runs + ops_step_logs)
   -> hc-web/ (Showcase 8501, Ops 8502, Static Metadata Site)
```
