"""M3 LightGBM + TreeSHAP pipeline for PROJ-002: Inpatient PLOS (UCI Diabetes, at-admission only)."""

from pathlib import Path
import sys

HC_ML_ROOT = Path(__file__).resolve().parents[2]
if str(HC_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(HC_ML_ROOT))

from pipelines.common_tabular_shap import TabularPipelineSpec, run_tabular_lgbm_shap

SPEC = TabularPipelineSpec(
    use_case="inpatient_plos",
    model_id="MOD-002",
    mart_table="sv_inpatient_admissions",
    id_col="encounter_id",
    target_col="is_prolonged_los",
    # Strictly at-admission features only (A7 zero-leakage contract)
    numeric_features=["prior_outpatient", "prior_emergency", "prior_inpatient"],
    categorical_features=[
        "age_band",
        "race",
        "gender",
        "admission_type",
        "admission_source",
        "primary_dx_group",
    ],
    output_prefix="plos",
)

if __name__ == "__main__":
    run_tabular_lgbm_shap(SPEC)
