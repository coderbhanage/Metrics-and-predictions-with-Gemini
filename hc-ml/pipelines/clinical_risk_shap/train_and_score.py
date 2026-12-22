"""M3 LightGBM + TreeSHAP pipeline for PROJ-003: Clinical Risk (10k Synthetic Vitals/Sepsis)."""

from pathlib import Path
import sys

HC_ML_ROOT = Path(__file__).resolve().parents[2]
if str(HC_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(HC_ML_ROOT))

from pipelines.common_tabular_shap import TabularPipelineSpec, run_tabular_lgbm_shap

SPEC = TabularPipelineSpec(
    use_case="clinical_risk_shap",
    model_id="MOD-003",
    mart_table="sv_clinical_risk_cohort",
    id_col="patient_id",
    target_col="readmission_30d",
    # Excludes `mortality` and `patient_id` to prevent target leakage
    numeric_features=[
        "age",
        "bmi",
        "systolic_bp",
        "diastolic_bp",
        "glucose",
        "cholesterol",
        "creatinine",
        "has_diabetes",
        "has_hypertension",
    ],
    categorical_features=["sex", "diagnosis"],
    output_prefix="clinical_risk",
)

if __name__ == "__main__":
    run_tabular_lgbm_shap(SPEC)
