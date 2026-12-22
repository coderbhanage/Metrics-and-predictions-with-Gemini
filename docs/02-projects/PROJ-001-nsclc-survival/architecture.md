---
id: PROJ-001-ARCH
type: project
status: production
related_metrics: ['MET-001']
related_predictions: ['MOD-001']
related_projects: [PROJ-001]
code_refs:
  - use-cases/nsclc-survival/README.md
  - hc-data/loaders/load_nsclc.py
  - hc-data/models/marts/sv_nsclc_cohort.sql
  - hc-ml/pipelines/nsclc_survival/score.py
  - hc-web/showcase/pages/1_NSCLC_Survival.py
---

# PROJ-001 Architecture

```text
use-cases/ (research + .ipynb)
   -> hc-data/ (loader -> stg_* view -> sv_* mart + dbt tests in warehouse/hc.duckdb)
   -> hc-ml/ (batch training + scoring + explainability -> DuckDB inference tables)
   -> hc-orchestrator/ (YAML DAG -> ops_pipeline_runs + ops_step_logs)
   -> hc-web/ (Showcase 8501, Ops 8502, Static Metadata Site)
```
