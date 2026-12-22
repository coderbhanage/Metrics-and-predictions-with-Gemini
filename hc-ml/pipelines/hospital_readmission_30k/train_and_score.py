"""M3 LightGBM + TreeSHAP pipeline for PROJ-004: Hospital 30-Day Readmission (30k Scale)."""

from pathlib import Path
import sys

HC_ML_ROOT = Path(__file__).resolve().parents[2]
if str(HC_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(HC_ML_ROOT))

from pipelines.common_tabular_shap import TabularPipelineSpec, run_tabular_lgbm_shap

SPEC = TabularPipelineSpec(
    use_case="hospital_readmission_30k",
    model_id="MOD-004",
    mart_table="sv_readmission_30k_cohort",
    id_col="patient_id",
    target_col="readmitted_30d",
    numeric_features=[
        "age",
        "systolic_bp",
        "diastolic_bp",
        "cholesterol",
        "bmi",
        "has_diabetes",
        "has_hypertension",
        "medication_count",
        "length_of_stay",
    ],
    categorical_features=["gender", "discharge_destination"],
    output_prefix="readmission_30k",
)

if __name__ == "__main__":
    run_tabular_lgbm_shap(SPEC)
