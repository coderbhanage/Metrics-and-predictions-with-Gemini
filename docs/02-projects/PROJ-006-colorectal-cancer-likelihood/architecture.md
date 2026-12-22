---
id: PROJ-006-ARCH
type: project
status: active
related_metrics: ['MET-006']
related_predictions: ['MOD-005']
related_projects: [PROJ-006]
code_refs:
  - use-cases/colorectal-cancer-likelihood/README.md
  - hc-data/loaders/load_colorectal_synthetic.py
  - hc-data/models/marts/sv_colorectal_screening.sql
  - hc-ml/pipelines/colorectal_cancer/train_and_score.py
---

# PROJ-006 Architecture

```text
use-cases/ (research + .ipynb)
   -> hc-data/ (loader -> stg_* view -> sv_* mart + dbt tests in warehouse/hc.duckdb)
   -> hc-ml/ (batch training + scoring + explainability -> DuckDB inference tables)
   -> hc-orchestrator/ (YAML DAG -> ops_pipeline_runs + ops_step_logs)
   -> hc-web/ (Showcase 8501, Ops 8502, Static Metadata Site)
```
