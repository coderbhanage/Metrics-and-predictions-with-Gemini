---
id: PROJ-002-DEC
type: project
status: active
related_metrics: ['MET-002']
related_predictions: ['MOD-002']
related_projects: [PROJ-002]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-002 Decisions & Guardrails

- **Key Project Decision:** Zero-leakage contract (A7): excludes time_in_hospital and all during-stay lab/medication/discharge counts.
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
