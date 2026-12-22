---
id: PAT-001
type: pattern
status: production
related_metrics: ['MET-001', 'MET-002', 'MET-003', 'MET-004', 'MET-005', 'MET-006']
related_predictions: []
related_projects: ['PROJ-001', 'PROJ-002', 'PROJ-003', 'PROJ-004', 'PROJ-005', 'PROJ-006']
code_refs:
  - hc-data/dbt_project.yml
  - hc-data/models/marts/schema.yml
---

# PAT-001: DuckDB + dbt-core Staging View to Governed Semantic Mart

## Why Promoted (Rule of Two)
Proven across multiple parallel use cases in this repository.

## Pattern
Every dataset loads raw rows into `raw_*`, cleans/parses in a `stg_*` view, and materializes a tested `sv_*` table holding all business definitions once.
