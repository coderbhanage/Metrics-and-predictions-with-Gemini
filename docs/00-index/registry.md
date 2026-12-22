---
id: KB-INDEX
type: pattern
status: production
related_metrics: [MET-001, MET-002, MET-003, MET-004, MET-005, MET-006]
related_predictions: [MOD-001, MOD-002, MOD-003, MOD-004, MOD-005]
related_projects: [PROJ-001, PROJ-002, PROJ-003, PROJ-004, PROJ-005, PROJ-006]
code_refs:
  - use-cases/README.md
  - hc-data/models/marts/schema.yml
  - hc-orchestrator/pipelines.yml
  - hc-web/metadata-site/build_site.py
---

# Knowledge Base Master Registry

> **Not for clinical use.** All datasets are public, de-identified, or synthetic/experimental.  
> Governed by [`workspace-rules.md`](workspace-rules.md) and [`kb-protocol.md`](kb-protocol.md).

## Projects (`PROJ-`)

| ID | Use Case | Status | Metrics | Predictions | Code / Research Root |
|---|---|---|---|---|---|
| [PROJ-001](../02-projects/PROJ-001-nsclc-survival/README.md) | NSCLC Lung Cancer Survival | `production` | [MET-001](../03-metrics/MET-001-nsclc-survival-cohort.md) | [MOD-001](../04-predictions/MOD-001-nsclc-cox-aft.md) | `use-cases/nsclc-survival/` |
| [PROJ-002](../02-projects/PROJ-002-inpatient-plos/README.md) | Inpatient Prolonged LOS (UCI Diabetes) | `active` | [MET-002](../03-metrics/MET-002-inpatient-plos.md) | [MOD-002](../04-predictions/MOD-002-plos-lgbm-shap.md) | `use-cases/inpatient-plos/` |
| [PROJ-003](../02-projects/PROJ-003-clinical-risk-shap/README.md) | Clinical Risk & TreeSHAP (10k Vitals/Sepsis) | `active` | [MET-003](../03-metrics/MET-003-clinical-readmission-risk.md) | [MOD-003](../04-predictions/MOD-003-clinical-risk-lgbm-shap.md) | `use-cases/clinical-risk-shap/` |
| [PROJ-004](../02-projects/PROJ-004-hospital-readmission-30k/README.md) | Hospital 30-Day Readmission (30k) | `active` | [MET-004](../03-metrics/MET-004-readmission-30k.md) | [MOD-004](../04-predictions/MOD-004-readmission-30k-lgbm-shap.md) | `use-cases/hospital-readmission-30k/` |
| [PROJ-005](../02-projects/PROJ-005-hospital-ops-analytics/README.md) | Hospital Ops & LOS/Cost Analytics (5k) | `active` | [MET-005](../03-metrics/MET-005-hospital-ops-kpis.md) | — | `use-cases/hospital-ops-analytics/` |
| [PROJ-006](../02-projects/PROJ-006-colorectal-cancer-likelihood/README.md) | Likelihood of Colorectal Cancer *(Experimental Synthetic)* | `active` | [MET-006](../03-metrics/MET-006-colorectal-screening-cohort.md) | [MOD-005](../04-predictions/MOD-005-colorectal-lgbm-shap.md) | `use-cases/colorectal-cancer-likelihood/` |

## Ideas & Backlog (`IDEA-`)

| ID | Title | Status | Target Milestone |
|---|---|---|---|
| [IDEA-001](../01-ideas/IDEA-001-oncology-clinical-trials.md) | Global Oncology Clinical Trials (2020–2024) | `seed` | M5 |
| [IDEA-002](../01-ideas/IDEA-002-clinical-nlp-ner.md) | Clinical NLP NER (Diseases & Treatments CRF) | `seed` | M5 |

## Governed Metrics (`MET-`)

| ID | Semantic View (`hc-data`) | Grain | Project |
|---|---|---|---|
| [MET-001](../03-metrics/MET-001-nsclc-survival-cohort.md) | `sv_nsclc_cohort` | 1 row / patient (`patient_id`) | `PROJ-001` |
| [MET-002](../03-metrics/MET-002-inpatient-plos.md) | `sv_inpatient_admissions` | 1 row / encounter (`encounter_id`) | `PROJ-002` |
| [MET-003](../03-metrics/MET-003-clinical-readmission-risk.md) | `sv_clinical_risk_cohort` | 1 row / patient (`patient_id`) | `PROJ-003` |
| [MET-004](../03-metrics/MET-004-readmission-30k.md) | `sv_readmission_30k_cohort` | 1 row / patient (`patient_id`) | `PROJ-004` |
| [MET-005](../03-metrics/MET-005-hospital-ops-kpis.md) | `sv_hospital_ops_visits` | 1 row / visit (`patient_id`) | `PROJ-005` |
| [MET-006](../03-metrics/MET-006-colorectal-screening-cohort.md) | `sv_colorectal_screening` | 1 row / screening (`patient_id`) | `PROJ-006` |

## Prediction Contracts & Model Cards (`MOD-`)

| ID | Model Family & Explainability | Target | Project |
|---|---|---|---|
| [MOD-001](../04-predictions/MOD-001-nsclc-cox-aft.md) | KM + Cox PH + Lognormal AFT (HRs + Quantiles) | Survival duration + death event | `PROJ-001` |
| [MOD-002](../04-predictions/MOD-002-plos-lgbm-shap.md) | LightGBM + TreeSHAP (Top 5) | `is_prolonged_los` (`>= 7d`, at admission) | `PROJ-002` |
| [MOD-003](../04-predictions/MOD-003-clinical-risk-lgbm-shap.md) | LightGBM + TreeSHAP (Top 5) | `readmission_30d` (excludes `mortality`) | `PROJ-003` |
| [MOD-004](../04-predictions/MOD-004-readmission-30k-lgbm-shap.md) | LightGBM + TreeSHAP (Top 5) | `readmitted_30d` (at discharge) | `PROJ-004` |
| [MOD-005](../04-predictions/MOD-005-colorectal-lgbm-shap.md) | LightGBM + TreeSHAP (Top 5) | `colorectal_cancer_flag` *(synthetic)* | `PROJ-006` |

## Reusable Patterns (`PAT-`, Rule of Two)

| ID | Pattern | Proven In |
|---|---|---|
| [PAT-001](../05-patterns/PAT-001-duckdb-dbt-semantic-mart.md) | DuckDB + `dbt-core` Staging View → Semantic Mart + Schema Tests | `PROJ-001`..`PROJ-006` (6 pipelines) |
| [PAT-002](../05-patterns/PAT-002-short-lived-readonly-duckdb-web.md) | Short-Lived Read-Only DuckDB Connections in Web Apps | `hc-web/showcase`, `hc-web/ops`, `hc-web/metadata-site` |
| [PAT-003](../05-patterns/PAT-003-yaml-dag-orchestrator.md) | Declarative YAML DAG Orchestrator with DuckDB Run Logs | `PROJ-001`..`PROJ-006` (6 pipelines) |
| [PAT-004](../05-patterns/PAT-004-tabular-lgbm-treeshap.md) | Shared Tabular LightGBM + TreeSHAP Batch Scoring Engine | `PROJ-002`, `PROJ-003`, `PROJ-004`, `PROJ-006` (4 pipelines) |
