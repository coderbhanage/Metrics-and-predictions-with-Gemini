---
id: PROJ-002-ARCH
type: project
status: active
related_metrics: ['MET-002']
related_predictions: ['MOD-002']
related_projects: [PROJ-002]
code_refs:
  - use-cases/inpatient-plos/README.md
  - hc-data/loaders/load_inpatient.py
  - hc-data/models/marts/sv_inpatient_admissions.sql
  - hc-ml/pipelines/inpatient_plos/train_and_score.py
---

# PROJ-002 Architecture

```text
use-cases/ (research + .ipynb)
   -> hc-data/ (loader -> stg_* view -> sv_* mart + dbt tests in warehouse/hc.duckdb)
   -> hc-ml/ (batch training + scoring + explainability -> DuckDB inference tables)
   -> hc-orchestrator/ (YAML DAG -> ops_pipeline_runs + ops_step_logs)
   -> hc-web/ (Showcase 8501, Ops 8502, Static Metadata Site)
```
