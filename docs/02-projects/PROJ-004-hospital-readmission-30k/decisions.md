---
id: PROJ-004-DEC
type: project
status: active
related_metrics: ['MET-004']
related_predictions: ['MOD-004']
related_projects: [PROJ-004]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-004 Decisions & Guardrails

- **Key Project Decision:** dbt staging parses blood_pressure ('130/72') into integer systolic_bp and diastolic_bp.
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
