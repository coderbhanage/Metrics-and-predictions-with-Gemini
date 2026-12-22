---
id: PROJ-006-DEC
type: project
status: active
related_metrics: ['MET-006']
related_predictions: ['MOD-005']
related_projects: [PROJ-006]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-006 Decisions & Guardrails

- **Key Project Decision:** Decision D9: skipped 1-2 GB image CNN dataset to keep experimental MVP fast, tabular, and TreeSHAP-compatible.
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
