---
id: PROJ-005-DEC
type: project
status: active
related_metrics: ['MET-005']
related_predictions: []
related_projects: [PROJ-005]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-005 Decisions & Guardrails

- **Key Project Decision:** KPI analytics use case; readmission_risk verified as continuous float (0.01-0.84), tiered in dbt staging.
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
