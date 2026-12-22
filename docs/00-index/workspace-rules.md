---
description: Core workspace rules for Metrics-and-predictions-with-Gemini (repo discovery, KB linking, and parallel use-case builds).
---

# Workspace Rules: Metrics & Predictions with Gemini

## Phase 0 — Mandatory Repo Audit (Run Before Creating Anything)
Before scaffolding new folders, docs, or code in any session:
1. Scan the repository tree (`README.md`, existing directories, SQL/dbt models, Python scripts, notebooks, and configs).
2. Summarize what already exists and propose how new Knowledge Base files or use-case modules map onto the existing structure.
3. **Never** delete, rename, or restructure existing directories or working pipelines without explicit approval.
4. Present a concise file-change plan and wait for confirmation before writing files or running terminal commands.

## Core Architecture & Parallel Build Standards
- **Single Source of Truth:** Keep business metric definitions (dbt marts, Snowflake Semantic Views, Verified Queries) and ML prediction contracts (features, targets, model cards, SHAP drivers) decoupled from individual project write-ups so parallel use cases reuse them without drift.
- **No Raw Data or Secrets in Git:** Never commit `.env` files, API keys, credentials, or raw Kaggle CSVs. Put raw datasets in `data/raw/` (gitignored) and document the exact Kaggle dataset slug, download date, and schema in the use-case docs.
- **Incremental, Verifiable Changes:** Build in vertical slices (1. Schema & Audit → 2. Metric Contract → 3. Baseline Model & Eval → 4. Explainability & KB Registration).