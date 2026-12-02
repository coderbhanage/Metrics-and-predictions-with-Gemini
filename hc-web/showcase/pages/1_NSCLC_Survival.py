"""Interactive Plotly showcase page for Use Case 1: NSCLC Lung Cancer Survival Analysis."""

from pathlib import Path
import sys

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

WEB_ROOT = Path(__file__).resolve().parents[2]
if str(WEB_ROOT) not in sys.path:
    sys.path.insert(0, str(WEB_ROOT))

from shared.db import read_df, table_exists
from shared.tools import ALLOWED_NSCLC_GROUP_BY, SMALL_GROUP_MIN, get_nsclc_kpi

st.set_page_config(
    page_title="NSCLC Survival Analysis",
    page_icon="🫁",
    layout="wide",
)

st.title("NSCLC Lung Cancer Survival Analysis")
st.warning("Demo with public data. Not for clinical use.")

REQUIRED_TABLES = [
    "sv_nsclc_cohort",
    "nsclc_km_curves",
    "nsclc_km_at_risk",
    "nsclc_cox_summary",
    "nsclc_aft_comparison",
    "nsclc_predictions",
    "nsclc_model_metadata",
]
missing_tables = [t for t in REQUIRED_TABLES if not table_exists(t)]
if missing_tables:
    st.error(
        "NSCLC warehouse tables are not ready yet. "
        f"Missing: {', '.join(missing_tables)}."
    )
    st.code("python hc-orchestrator/runner.py --use-case nsclc_survival", language="bash")
    st.stop()

cohort = read_df("SELECT * FROM sv_nsclc_cohort")
meta = read_df("SELECT * FROM nsclc_model_metadata LIMIT 1").iloc[0]

# Top KPI strip
k1, k2, k3, k4, k5 = st.columns(5)
deaths = int((cohort["event"] == 1).sum())
censored = int((cohort["event"] == 0).sum())
k1.metric("Cohort Patients", f"{len(cohort):,}")
k2.metric("Observed Deaths", f"{deaths} ({100.0 * deaths / len(cohort):.1f}%)")
k3.metric("Right-Censored", f"{censored} ({100.0 * censored / len(cohort):.1f}%)")
k4.metric("Cox Test C-Index", f"{float(meta['cox_test_c_index']):.3f}")
k5.metric(
    f"Best AFT ({meta['best_aft_model']})",
    f"C = {float(meta['best_aft_c_index']):.3f}",
)

tab_eda, tab_km, tab_cox, tab_aft = st.tabs(
    [
        "1. Cohort & Missingness",
        "2. Kaplan-Meier Curves",
        "3. Cox Hazard Ratios",
        "4. Parametric AFT & Predictions",
    ]
)

with tab_eda:
    c1, c2 = st.columns(2)

    with c1:
        miss_df = read_df(
            """
            SELECT 'age' AS variable, SUM(CASE WHEN is_age_missing THEN 1 ELSE 0 END) AS missing_count FROM sv_nsclc_cohort
            UNION ALL
            SELECT 'clinical_t_stage', SUM(CASE WHEN is_t_stage_missing THEN 1 ELSE 0 END) FROM sv_nsclc_cohort
            UNION ALL
            SELECT 'overall_stage', SUM(CASE WHEN is_overall_stage_missing THEN 1 ELSE 0 END) FROM sv_nsclc_cohort
            UNION ALL
            SELECT 'histology', SUM(CASE WHEN is_histology_missing THEN 1 ELSE 0 END) FROM sv_nsclc_cohort
            ORDER BY missing_count DESC
            """
        )
        fig_miss = px.bar(
            miss_df,
            x="missing_count",
            y="variable",
            orientation="h",
            title="Missing Values per Clinical Variable",
            color_discrete_sequence=["#d66b55"],
        )
        st.plotly_chart(fig_miss, width="stretch")

    with c2:
        stage_df = cohort.assign(overall_stage=cohort["overall_stage"].fillna("Missing"))
        fig_stage = px.histogram(
            stage_df,
            x="overall_stage",
            color="event_label",
            barmode="group",
            title="Overall Stage by Outcome",
            color_discrete_map={"Death": "#c85b45", "Right-censored": "#3d8291"},
        )
        st.plotly_chart(fig_stage, width="stretch")

    box_col = st.selectbox(
        "Explore Survival Duration & Age by Covariate",
        options=["overall_stage", "histology", "gender", "age_bucket"],
        index=0,
    )
    b1, b2 = st.columns(2)
    plot_df = cohort.assign(**{box_col: cohort[box_col].fillna("Missing").astype(str)})
    with b1:
        st.plotly_chart(
            px.box(
                plot_df,
                x=box_col,
                y="duration",
                color="event_label",
                title=f"Observed Follow-up Duration (days) by {box_col}",
            ),
            width="stretch",
        )
    with b2:
        st.plotly_chart(
            px.box(
                plot_df,
                x=box_col,
                y="age",
                color="event_label",
                title=f"Age Distribution by {box_col}",
            ),
            width="stretch",
        )

    st.subheader(f"Governed KPI Summary (groups < {SMALL_GROUP_MIN} suppressed)")
    kpi_dim = st.selectbox(
        "Group KPI by",
        options=list(ALLOWED_NSCLC_GROUP_BY.keys()),
        index=0,
        key="kpi_dim",
    )
    st.dataframe(get_nsclc_kpi(kpi_dim), width="stretch", hide_index=True)

with tab_km:
    km_all = read_df("SELECT DISTINCT covariate FROM nsclc_km_curves ORDER BY covariate")
    cov_choice = st.selectbox(
        "Select Covariate for Kaplan-Meier Survival Curves",
        options=km_all["covariate"].tolist(),
        index=0,
    )
    km_df = read_df(
        "SELECT * FROM nsclc_km_curves WHERE covariate = ? ORDER BY group_value, timeline",
        params=[cov_choice],
    )
    risk_df = read_df(
        "SELECT group_value, checkpoint_day, at_risk_count FROM nsclc_km_at_risk WHERE covariate = ? ORDER BY group_value, checkpoint_day",
        params=[cov_choice],
    )

    p_val = km_df["logrank_p"].dropna().iloc[0] if not km_df["logrank_p"].dropna().empty else np.nan
    title_suffix = f" (multivariate log-rank p = {p_val:.4g})" if not np.isnan(p_val) else ""

    fig_km = go.Figure()
    palette = px.colors.qualitative.Set2
    for idx, (grp, gdf) in enumerate(km_df.groupby("group_value")):
        color = palette[idx % len(palette)]
        fig_km.add_trace(
            go.Scatter(
                x=gdf["timeline"],
                y=gdf["survival_prob"],
                mode="lines",
                line=dict(shape="hv", width=2.4, color=color),
                name=str(grp),
            )
        )
        fig_km.add_trace(
            go.Scatter(
                x=list(gdf["timeline"]) + list(gdf["timeline"][::-1]),
                y=list(gdf["ci_upper"]) + list(gdf["ci_lower"][::-1]),
                fill="toself",
                fillcolor=color,
                opacity=0.14,
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip",
            )
        )
    fig_km.update_layout(
        title=f"Kaplan-Meier Survival by {cov_choice}{title_suffix}",
        xaxis_title="Days",
        yaxis_title="Estimated Survival Probability",
        yaxis=dict(range=[0, 1.03]),
        hovermode="x unified",
    )
    st.plotly_chart(fig_km, width="stretch")

    if not risk_df.empty:
        st.subheader("Number at Risk Table")
        pivot_risk = risk_df.pivot(
            index="group_value", columns="checkpoint_day", values="at_risk_count"
        )
        pivot_risk.columns = [f"Day {int(c)}" for c in pivot_risk.columns]
        st.dataframe(pivot_risk.reset_index().rename(columns={"group_value": "Group"}), width="stretch", hide_index=True)

with tab_cox:
    cox_df = read_df("SELECT * FROM nsclc_cox_summary ORDER BY hazard_ratio")
    ph_df = read_df("SELECT * FROM nsclc_ph_diagnostics ORDER BY p_value")

    c1, c2 = st.columns([3, 2])
    with c1:
        fig_hr = go.Figure()
        fig_hr.add_trace(
            go.Scatter(
                x=cox_df["hazard_ratio"],
                y=cox_df["predictor"],
                mode="markers",
                marker=dict(size=9, color="#287f86"),
                error_x=dict(
                    type="data",
                    symmetric=False,
                    array=(cox_df["hr_upper_95"] - cox_df["hazard_ratio"]).clip(lower=0),
                    arrayminus=(cox_df["hazard_ratio"] - cox_df["hr_lower_95"]).clip(lower=0),
                    color="#7c999a",
                ),
                hovertemplate="<b>%{y}</b><br>HR: %{x:.2f}<extra></extra>",
            )
        )
        fig_hr.add_vline(x=1.0, line_dash="dash", line_color="#c85b45")
        fig_hr.update_layout(
            title="Cox Proportional Hazards — Hazard Ratios (Log Scale, 95% CI)",
            xaxis_title="Hazard Ratio (log scale)",
            xaxis_type="log",
            height=max(420, 32 * len(cox_df)),
        )
        st.plotly_chart(fig_hr, width="stretch")

    with c2:
        st.subheader("Cox Model Summary")
        st.caption(
            f"Train C-index: **{float(meta['cox_train_c_index']):.3f}** | "
            f"Held-out Test C-index: **{float(meta['cox_test_c_index']):.3f}**"
        )
        st.dataframe(
            cox_df[["predictor", "hazard_ratio", "hr_lower_95", "hr_upper_95", "p_value"]].sort_values("p_value"),
            width="stretch",
            hide_index=True,
        )

    if not ph_df.empty:
        st.subheader("Schoenfeld Proportional-Hazards Assumption Diagnostic")
        st.dataframe(ph_df, width="stretch", hide_index=True)

with tab_aft:
    aft_comp = read_df("SELECT * FROM nsclc_aft_comparison ORDER BY train_aic")
    preds = read_df("SELECT * FROM nsclc_predictions ORDER BY patient_id")

    a1, a2 = st.columns(2)
    with a1:
        st.plotly_chart(
            px.bar(
                aft_comp,
                x="distribution",
                y="train_aic",
                color="is_best",
                title="Parametric AFT Comparison — Training AIC (lower is better)",
            ),
            width="stretch",
        )
    with a2:
        st.plotly_chart(
            px.bar(
                aft_comp,
                x="distribution",
                y="test_c_index",
                color="is_best",
                title="Parametric AFT Comparison — Held-Out Test C-Index (higher is better)",
            ),
            width="stretch",
        )

    st.subheader(f"Held-Out Test Predictions (Best AFT: {meta['best_aft_model']} + Cox Risk)")
    selected_pid = st.selectbox(
        "Inspect Individual Test Patient (de-identified TCIA ID)",
        options=["All test patients"] + preds["patient_id"].tolist(),
        index=0,
    )
    view_df = preds if selected_pid == "All test patients" else preds[preds["patient_id"] == selected_pid]
    st.dataframe(
        view_df[
            [
                "patient_id",
                "age_bucket",
                "overall_stage",
                "event_label",
                "observed_duration",
                "cox_risk_500d",
                "cox_risk_1000d",
                "pred_p25_days",
                "pred_median_days",
                "pred_p75_days",
            ]
        ],
        width="stretch",
        hide_index=True,
    )
