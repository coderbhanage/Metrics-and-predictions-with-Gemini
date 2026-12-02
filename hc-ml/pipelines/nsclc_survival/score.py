"""Batch-score NSCLC survival models and write pre-computed tables to DuckDB."""

from datetime import datetime, timezone
from pathlib import Path
import sys

import duckdb
import pandas as pd

# Allow running either as `python -m pipelines.nsclc_survival.score` or directly by path.
HC_ML_ROOT = Path(__file__).resolve().parents[2]
if str(HC_ML_ROOT) not in sys.path:
    sys.path.insert(0, str(HC_ML_ROOT))

from pipelines.nsclc_survival.preprocess import (
    DB_PATH,
    load_governed_cohort,
    split_and_impute,
)
from pipelines.nsclc_survival.train import (
    fit_aft_models,
    fit_cox_ph,
    fit_kaplan_meier,
)


def run_nsclc_scoring(db_path: Path = DB_PATH) -> None:
    cohort_df = load_governed_cohort(db_path)
    train_df, test_df, imputation_values = split_and_impute(cohort_df)

    km_curves_df, km_at_risk_df = fit_kaplan_meier(train_df)
    cox_summary_df, ph_diag_df, cox_risk_df, cox_train_c, cox_test_c = fit_cox_ph(
        train_df, test_df
    )
    aft_comp_df, aft_pred_df, best_info = fit_aft_models(train_df, test_df)

    predictions_df = (
        test_df[
            [
                "patient_id",
                "age",
                "age_bucket",
                "overall_stage",
                "histology",
                "gender",
                "event",
                "event_label",
                "duration",
            ]
        ]
        .rename(columns={"duration": "observed_duration"})
        .merge(cox_risk_df, on="patient_id", how="left")
        .merge(aft_pred_df, on="patient_id", how="left")
    )

    metadata_df = pd.DataFrame(
        [
            {
                "run_at": datetime.now(timezone.utc).isoformat(),
                "total_rows": int(len(cohort_df)),
                "train_rows": int(len(train_df)),
                "test_rows": int(len(test_df)),
                "train_event_rate": round(float(train_df["event"].mean()), 4),
                "cox_train_c_index": round(cox_train_c, 4),
                "cox_test_c_index": round(cox_test_c, 4),
                "best_aft_model": best_info["best_aft_model"],
                "best_aft_c_index": round(best_info["best_aft_c_index"], 4),
                "imputation_summary": str(imputation_values),
            }
        ]
    )

    tables = {
        "nsclc_km_curves": km_curves_df,
        "nsclc_km_at_risk": km_at_risk_df,
        "nsclc_cox_summary": cox_summary_df,
        "nsclc_ph_diagnostics": ph_diag_df,
        "nsclc_aft_comparison": aft_comp_df,
        "nsclc_predictions": predictions_df,
        "nsclc_model_metadata": metadata_df,
    }

    with duckdb.connect(str(db_path)) as con:
        for table_name, df in tables.items():
            con.register("tmp_df", df)
            con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM tmp_df")
            con.unregister("tmp_df")

    print(
        f"[hc-ml] NSCLC scoring complete | train={len(train_df)} test={len(test_df)} | "
        f"Cox test C={cox_test_c:.3f} | Best AFT={best_info['best_aft_model']} "
        f"(C={best_info['best_aft_c_index']:.3f}) | tables written={len(tables)}"
    )


if __name__ == "__main__":
    run_nsclc_scoring()
