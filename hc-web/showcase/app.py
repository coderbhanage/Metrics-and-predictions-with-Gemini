"""Website 1 (Port 8501): Healthcare Metrics & Predictions — Analytics Showcase."""

from pathlib import Path
import sys

import streamlit as st

WEB_ROOT = Path(__file__).resolve().parents[1]
if str(WEB_ROOT) not in sys.path:
    sys.path.insert(0, str(WEB_ROOT))

from shared.db import db_exists, read_df, table_exists

st.set_page_config(
    page_title="Healthcare Analytics Showcase",
    page_icon="📊",
    layout="wide",
)

st.title("Healthcare Metrics & Predictions Showcase")
st.warning("Demo with public data. Not for clinical use.")

st.markdown(
    """
Welcome to the **Analytics & Graphs Showcase** (`hc-web/showcase`).  
Use the sidebar to explore interactive visualizations, governed KPIs, and model explanations for each business use case.
"""
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. NSCLC Lung Cancer Survival Analysis")
    if table_exists("nsclc_model_metadata"):
        meta = read_df("SELECT * FROM nsclc_model_metadata LIMIT 1").iloc[0]
        st.success("Pipeline Ready (Live in DuckDB)")
        m1, m2, m3 = st.columns(3)
        m1.metric("Patients", int(meta["total_rows"]))
        m2.metric("Cox Test C-Index", f"{float(meta['cox_test_c_index']):.3f}")
        m3.metric("Best AFT", str(meta["best_aft_model"]))
        st.caption(f"Last scored (UTC): {meta['run_at']}")
        st.info("Open **1 NSCLC Survival** in the left sidebar for interactive KM, Cox, and AFT charts.")
    else:
        st.info("Not yet populated in DuckDB. Run `nsclc_survival` from the **Ops Console** (port `8502`) or CLI.")

with col2:
    st.subheader("2. Inpatient Prolonged Length of Stay (PLOS)")
    if table_exists("plos_inference_results"):
        st.success("Pipeline Ready (Live in DuckDB)")
    else:
        st.info("Scheduled for **M2–M4**: UCI Diabetes (~101k stays), at-admission TreeSHAP, KPI drill-down, and guardrailed Gemini chat.")

st.divider()
if db_exists():
    runs = read_df(
        """
        SELECT run_id, use_case, status, triggered_by, started_at, duration_sec
        FROM ops_pipeline_runs
        ORDER BY started_at DESC
        LIMIT 5
        """
    ) if table_exists("ops_pipeline_runs") else None
    if runs is not None and not runs.empty:
        st.subheader("Recent Pipeline Runs")
        st.dataframe(runs, width="stretch", hide_index=True)
else:
    st.info("Warehouse file `warehouse/hc.duckdb` has not been created yet. Trigger a run from `hc-orchestrator/runner.py` or the Ops Console.")
