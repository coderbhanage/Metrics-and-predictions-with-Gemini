---
id: PROJ-004-ARCH
type: project
status: active
related_metrics: ['MET-004']
related_predictions: ['MOD-004']
related_projects: [PROJ-004]
code_refs:
  - use-cases/hospital-readmission-30k/README.md
  - hc-data/loaders/load_readmission_30k.py
  - hc-data/models/marts/sv_readmission_30k_cohort.sql
  - hc-ml/pipelines/hospital_readmission_30k/train_and_score.py
---

# PROJ-004 Architecture

```text
use-cases/ (research + .ipynb)
   -> hc-data/ (loader -> stg_* view -> sv_* mart + dbt tests in warehouse/hc.duckdb)
   -> hc-ml/ (batch training + scoring + explainability -> DuckDB inference tables)
   -> hc-orchestrator/ (YAML DAG -> ops_pipeline_runs + ops_step_logs)
   -> hc-web/ (Showcase 8501, Ops 8502, Static Metadata Site)
```
