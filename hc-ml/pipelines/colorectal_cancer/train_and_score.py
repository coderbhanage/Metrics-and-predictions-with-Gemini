"""M3 LightGBM + TreeSHAP pipeline for PROJ-006: Colorectal Cancer Likelihood (Experimental Synthetic)."""

from pathlib import Path
import sys

HC_ML_ROOT = Path(__file__).resolve().parents[2]
if str(HC_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(HC_ML_ROOT))

from pipelines.common_tabular_shap import TabularPipelineSpec, run_tabular_lgbm_shap

SPEC = TabularPipelineSpec(
    use_case="colorectal_cancer_likelihood",
    model_id="MOD-005",
    mart_table="sv_colorectal_screening",
    id_col="patient_id",
    target_col="colorectal_cancer_flag",
    numeric_features=[
        "age",
        "bmi",
        "smoking_pack_years",
        "family_history_crc",
        "polyp_history",
        "ibd_history",
        "fit_positive",
        "hemoglobin_g_dl",
        "cea_ng_ml",
        "rectal_bleeding",
        "unexplained_weight_loss",
    ],
    categorical_features=["sex"],
    output_prefix="colorectal",
)

if __name__ == "__main__":
    run_tabular_lgbm_shap(SPEC)
