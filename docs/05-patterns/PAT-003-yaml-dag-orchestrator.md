---
id: PAT-003
type: pattern
status: production
related_metrics: []
related_predictions: []
related_projects: ['PROJ-001', 'PROJ-002', 'PROJ-003', 'PROJ-004', 'PROJ-005', 'PROJ-006']
code_refs:
  - hc-orchestrator/pipelines.yml
  - hc-orchestrator/runner.py
  - hc-orchestrator/db_ops.py
---

# PAT-003: Declarative YAML DAG Orchestrator with DuckDB Run Metadata

## Why Promoted (Rule of Two)
Proven across multiple parallel use cases in this repository.

## Pattern
Define each use case as sequential commands in `pipelines.yml`; execute via `runner.py` and log run/step timing, exit codes, and stdout/stderr tails to `ops_pipeline_runs` and `ops_step_logs`.
