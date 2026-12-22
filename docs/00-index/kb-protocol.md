---
trigger: always_on
description: Enforces Knowledge Base folder layout, ID prefixes, YAML frontmatter, and bidirectional linking across Ideas, Projects, Metrics, Predictions, and Patterns.
---

# Knowledge Base & Cross-Linking Protocol

## Directory Layout (Create Only What Does Not Already Exist)
If equivalent folders already exist in the repo, map to them instead of duplicating:
- `docs/00-index/registry.md` — Master table linking `PROJ-`, `IDEA-`, `MET-`, `MOD-`, and `PAT-`.
- `docs/01-ideas/` — Raw hypotheses and RFCs (`IDEA-XXX-slug.md`).
- `docs/02-projects/` — Active parallel use cases (`PROJ-XXX-slug/README.md`, `architecture.md`, `decisions.md`).
- `docs/03-metrics/` — Governed metric & Semantic View contracts (`MET-XXX-slug.md`).
- `docs/04-predictions/` — Model cards, feature contracts, eval metrics, and SHAP mappings (`MOD-XXX-slug.md`).
- `docs/05-patterns/` — Reusable technical patterns (`PAT-XXX-slug.md`), promoted only on the second use ("Rule of Two").

## Mandatory YAML Frontmatter
Every Knowledge Base Markdown file must include:
```yaml
---
id: PROJ-XXX # IDEA- | PROJ- | MET- | MOD- | PAT-
type: project # idea | project | metric | prediction | pattern
status: seed # seed | active | backtested | production | paused
related_metrics: []
related_predictions: []
related_projects: []
code_refs: [] # relative paths to dbt models, SQL, or Python files
---