---
id: PROJ-003-DEC
type: project
status: active
related_metrics: ['MET-003']
related_predictions: ['MOD-003']
related_projects: [PROJ-003]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-003 Decisions & Guardrails

- **Key Project Decision:** Excludes mortality and patient_id from readmission predictors to prevent target leakage.
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
