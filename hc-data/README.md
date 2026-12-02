# hc-data — Data Ingestion & Governed Semantic Layer

**Role:** Single source of truth for all raw data loading, cleaning, business definitions, and data-quality tests. Writes into `../warehouse/hc.duckdb`.

## Structure
- `loaders/` — Python scripts that validate schemas and load raw CSVs from `../use-cases/<name>/data/` into DuckDB `raw_*` tables.
- `models/staging/` — `dbt-core` SQL models that standardize column names, data types, and nulls (`stg_*`).
- `models/marts/` — Governed semantic views (`sv_*`) holding all business metrics + `dbt` schema tests.

## Rules
- Never import code from `hc-ml/`, `hc-orchestrator/`, or `hc-web/`.
- All business logic (label rules, age buckets, exclusions) lives in `dbt` SQL models and is verified by `dbt test`.
