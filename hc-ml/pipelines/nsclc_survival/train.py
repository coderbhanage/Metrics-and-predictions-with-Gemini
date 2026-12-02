"""Fit Kaplan-Meier, Cox Proportional Hazards, and Parametric AFT survival models."""

from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd
from lifelines import (
    CoxPHFitter,
    KaplanMeierFitter,
    LogLogisticAFTFitter,
    LogNormalAFTFitter,
    WeibullAFTFitter,
)
from lifelines.statistics import multivariate_logrank_test, proportional_hazard_test
from lifelines.utils import concordance_index

from .preprocess import FEATURE_COLUMNS

SURVIVAL_FORMULA = (
    "age + C(clinical_t_stage) + C(clinical_n_stage) + C(clinical_m_stage) + "
    "C(overall_stage) + C(histology) + C(gender)"
)

KM_COVARIATES = [
    "gender",
    "age_bucket",
    "overall_stage",
    "histology",
    "clinical_t_stage",
    "clinical_n_stage",
    "clinical_m_stage",
]


def fit_kaplan_meier(train_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Compute KM survival curves, 95% CIs, log-rank p-values, and at-risk tables."""
    curve_rows = []
    risk_rows = []

    for col in KM_COVARIATES:
        subset = train_df[["duration", "event", col]].dropna()
        groups = list(subset.groupby(col, observed=True))

        logrank_p = np.nan
        if len(groups) > 1:
            logrank_p = float(
                multivariate_logrank_test(
                    subset["duration"], subset[col], subset["event"]
                ).p_value
            )

        max_time = float(subset["duration"].max())
        checkpoints = np.unique(np.linspace(0, max_time, 4).round().astype(int))

        for group_val, group_data in groups:
            if len(group_data) == 0:
                continue
            label = str(group_val)
            kmf = KaplanMeierFitter(label=label)
            kmf.fit(group_data["duration"], event_observed=group_data["event"])

            sf = kmf.survival_function_.reset_index()
            ci = kmf.confidence_interval_survival_function_.reset_index(drop=True)
            for idx in range(len(sf)):
                curve_rows.append(
                    {
                        "covariate": col,
                        "group_value": label,
                        "timeline": float(sf.iloc[idx, 0]),
                        "survival_prob": float(sf.iloc[idx, 1]),
                        "ci_lower": float(ci.iloc[idx, 0]),
                        "ci_upper": float(ci.iloc[idx, 1]),
                        "logrank_p": logrank_p,
                    }
                )

            for day in checkpoints:
                risk_rows.append(
                    {
                        "covariate": col,
                        "group_value": label,
                        "checkpoint_day": int(day),
                        "at_risk_count": int((group_data["duration"] >= day).sum()),
                    }
                )

    return pd.DataFrame(curve_rows), pd.DataFrame(risk_rows)


def fit_cox_ph(
    train_df: pd.DataFrame, test_df: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, float, float]:
    """Fit Cox PH model, run Schoenfeld PH test, and compute day-500/1000 risk."""
    model_cols = ["duration", "event", *FEATURE_COLUMNS]
    cox = CoxPHFitter()
    cox.fit(
        train_df[model_cols],
        duration_col="duration",
        event_col="event",
        formula=SURVIVAL_FORMULA,
    )

    train_c = float(cox.concordance_index_)
    test_partial_hazard = cox.predict_partial_hazard(test_df[model_cols])
    test_c = float(
        concordance_index(test_df["duration"], -test_partial_hazard, test_df["event"])
    )

    summary = cox.summary.reset_index().rename(columns={"covariate": "predictor"})
    summary["hazard_ratio"] = np.exp(summary["coef"])
    summary["hr_lower_95"] = np.exp(summary["coef lower 95%"])
    summary["hr_upper_95"] = np.exp(summary["coef upper 95%"])
    cox_summary_df = pd.DataFrame(
        {
            "predictor": summary["predictor"].astype(str),
            "coef": summary["coef"].astype(float),
            "hazard_ratio": summary["hazard_ratio"].astype(float),
            "hr_lower_95": summary["hr_lower_95"].astype(float),
            "hr_upper_95": summary["hr_upper_95"].astype(float),
            "p_value": summary["p"].astype(float),
            "train_c_index": train_c,
            "test_c_index": test_c,
        }
    )

    try:
        ph = proportional_hazard_test(cox, train_df[model_cols], time_transform="rank")
        ph_df = ph.summary.reset_index().rename(
            columns={"index": "predictor", "p": "p_value"}
        )
        ph_diag_df = pd.DataFrame(
            {
                "predictor": ph_df.iloc[:, 0].astype(str),
                "test_statistic": ph_df["test_statistic"].astype(float),
                "p_value": ph_df["p_value"].astype(float),
            }
        )
    except Exception:
        ph_diag_df = pd.DataFrame(columns=["predictor", "test_statistic", "p_value"])

    surv_probs = cox.predict_survival_function(test_df[model_cols], times=[500, 1000]).T
    cox_risk_df = pd.DataFrame(
        {
            "patient_id": test_df["patient_id"].values,
            "cox_risk_500d": (1.0 - surv_probs[500].values).astype(float),
            "cox_risk_1000d": (1.0 - surv_probs[1000].values).astype(float),
        }
    )

    return cox_summary_df, ph_diag_df, cox_risk_df, train_c, test_c


def fit_aft_models(
    train_df: pd.DataFrame, test_df: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Compare Lognormal, Log-logistic, and Weibull AFT models and score test quantiles."""
    model_cols = ["duration", "event", *FEATURE_COLUMNS]
    fitters = {
        "Lognormal": LogNormalAFTFitter(),
        "Log-logistic": LogLogisticAFTFitter(),
        "Weibull": WeibullAFTFitter(),
    }

    rows = []
    fitted_models = {}
    for name, fitter in fitters.items():
        try:
            fitter.fit(
                train_df[model_cols],
                duration_col="duration",
                event_col="event",
                formula=SURVIVAL_FORMULA,
            )
            median_pred = fitter.predict_median(test_df[FEATURE_COLUMNS])
            c_idx = float(
                concordance_index(test_df["duration"], median_pred, test_df["event"])
            )
            fitted_models[name] = fitter
            rows.append(
                {
                    "distribution": name,
                    "train_aic": float(fitter.AIC_),
                    "test_c_index": c_idx,
                }
            )
        except Exception as err:
            print(f"[hc-ml] Warning: AFT {name} failed to converge: {err}")

    if not rows:
        raise RuntimeError("No parametric AFT model converged on NSCLC training data.")

    comp_df = pd.DataFrame(rows).sort_values("train_aic").reset_index(drop=True)
    best_name = str(comp_df.iloc[0]["distribution"])
    best_c = float(comp_df.iloc[0]["test_c_index"])
    comp_df["is_best"] = comp_df["distribution"] == best_name

    best_aft = fitted_models[best_name]
    pred_frame = test_df[FEATURE_COLUMNS].copy()
    # In lifelines, predict_percentile(p) expects survival probability p -> reverse for event quantiles.
    aft_pred_df = pd.DataFrame(
        {
            "patient_id": test_df["patient_id"].values,
            "aft_model": best_name,
            "pred_p25_days": best_aft.predict_percentile(pred_frame, p=0.75).values.astype(float),
            "pred_median_days": best_aft.predict_percentile(pred_frame, p=0.50).values.astype(float),
            "pred_p75_days": best_aft.predict_percentile(pred_frame, p=0.25).values.astype(float),
        }
    )

    best_info = {"best_aft_model": best_name, "best_aft_c_index": best_c}
    return comp_df, aft_pred_df, best_info
