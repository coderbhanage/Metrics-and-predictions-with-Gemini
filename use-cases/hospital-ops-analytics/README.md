# Use Case: Hospital Operations & LOS/Cost Analytics

> **Disclaimer:** Synthetic patient analytics dataset (CC BY-SA 4.0, zero PHI). **Not for clinical use.**

## Source
- Kaggle: `abbas829/healthcare-patient-analytics-dataset` (~93 KB CSV)

## Purpose
Hierarchical operational KPI drill-downs (`region → department → visit_type → treatment_type`) for length of stay, treatment cost, and readmission risk categories.
*(Leakage rule: exclude post-visit `recovery_score` and `treatment_cost` if training at-admission predictors.)*
