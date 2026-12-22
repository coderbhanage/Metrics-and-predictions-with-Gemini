---
id: PAT-002
type: pattern
status: production
related_metrics: []
related_predictions: []
related_projects: ['PROJ-001', 'PROJ-002', 'PROJ-003', 'PROJ-004', 'PROJ-005', 'PROJ-006']
code_refs:
  - hc-web/shared/db.py
  - hc-web/metadata-site/build_site.py
---

# PAT-002: Short-Lived Read-Only DuckDB Connections in Web & Static Builders

## Why Promoted (Rule of Two)
Proven across multiple parallel use cases in this repository.

## Pattern
Always wrap read queries in `with duckdb.connect(db_path, read_only=True)` so DuckDB locks never collide with `hc-orchestrator` pipeline writes.
