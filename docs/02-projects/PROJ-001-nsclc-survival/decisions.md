---
id: PROJ-001-DEC
type: project
status: production
related_metrics: ['MET-001']
related_predictions: ['MOD-001']
related_projects: [PROJ-001]
code_refs:
  - docs/ASSUMPTIONS_AND_DECISIONS.md
---

# PROJ-001 Decisions & Guardrails

- **Key Project Decision:** Live end-to-end in M1 (Showcase port 8501 + Ops port 8502).
- **Global Guardrails:** Public/synthetic data only (zero PHI), `< 10` small-group suppression, short-lived read-only DuckDB web queries.
