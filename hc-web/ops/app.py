"""Website 2 (Port 8502): Job Monitoring & Pipeline Orchestration Console."""

from pathlib import Path
import subprocess
import sys

import streamlit as st
import yaml

WEB_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = WEB_ROOT.parent
if str(WEB_ROOT) not in sys.path:
    sys.path.insert(0, str(WEB_ROOT))

from shared.db import db_exists, list_warehouse_tables, read_df, table_exists

PIPELINES_YML = REPO_ROOT / "hc-orchestrator" / "pipelines.yml"
RUNNER_SCRIPT = REPO_ROOT / "hc-orchestrator" / "runner.py"

st.set_page_config(
    page_title="Pipeline Ops & Orchestrator",
    page_icon="⚙️",
    layout="wide",
)

st.title("Job Monitoring & Pipeline Orchestration Console")
st.warning("Demo with public data. Not for clinical use.")


def _load_pipelines() -> dict:
    with open(PIPELINES_YML, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["pipelines"]


def _python_exec() -> str:
    venv_py = REPO_ROOT / ".venv" / "bin" / "python"
    return str(venv_py) if venv_py.exists() else sys.executable


pipelines = _load_pipelines()
runs_df = (
    read_df("SELECT * FROM ops_pipeline_runs ORDER BY started_at DESC")
    if table_exists("ops_pipeline_runs")
    else None
)
tables_df = list_warehouse_tables() if db_exists() else None

# KPI strip
k1, k2, k3, k4 = st.columns(4)
total_runs = 0 if runs_df is None else len(runs_df)
success_runs = 0 if (runs_df is None or runs_df.empty) else int((runs_df["status"] == "SUCCESS").sum())
active_count = sum(1 for p in pipelines.values() if p.get("status") == "active")
table_count = 0 if tables_df is None else len(tables_df)

k1.metric("Total Pipeline Runs", total_runs)
k2.metric("Success Rate", f"{(100.0 * success_runs / total_runs):.0f}%" if total_runs else "—")
k3.metric("Active Use Cases", f"{active_count} / {len(pipelines)}")
k4.metric("Warehouse Tables & Views", table_count)

st.divider()
st.subheader("Trigger Use-Case Pipelines")

pipeline_items = list(pipelines.items())
for row_start in range(0, len(pipeline_items), 2):
    row_slice = pipeline_items[row_start : row_start + 2]
    cols = st.columns(2)
    for col_idx, (key, cfg) in enumerate(row_slice):
        with cols[col_idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['display_name']}")
                st.caption(cfg.get("description", ""))
                status = cfg.get("status", "unknown")
                if status == "active":
                    st.success("Status: Active")
                    steps = cfg.get("steps", [])
                    st.markdown("**DAG Steps:** " + " → ".join(s["name"] for s in steps))
                    if st.button(f"Run `{key}` Now", key=f"run_{key}", type="primary"):
                        with st.spinner(f"Running pipeline `{key}`..."):
                            proc = subprocess.run(
                                [_python_exec(), str(RUNNER_SCRIPT), "--use-case", key, "--triggered-by", "ops_ui"],
                                cwd=str(REPO_ROOT),
                                capture_output=True,
                                text=True,
                            )
                        if proc.returncode == 0:
                            st.success(f"`{key}` finished successfully!")
                        else:
                            st.error(f"`{key}` failed (exit code {proc.returncode}).")
                        with st.expander("Last Execution Output", expanded=(proc.returncode != 0)):
                            st.code((proc.stdout or "") + "\n" + (proc.stderr or ""), language="text")
                        st.rerun()
                else:
                    st.info(f"Status: {status} (scheduled for upcoming milestone)")

st.divider()
left, right = st.columns([3, 2])

with left:
    st.subheader("Pipeline Run History")
    if runs_df is None or runs_df.empty:
        st.info("No pipeline runs recorded yet. Trigger an active pipeline above.")
    else:
        st.dataframe(runs_df, width="stretch", hide_index=True)

        selected_run = st.selectbox(
            "Inspect Step-by-Step Logs for Run ID",
            options=runs_df["run_id"].tolist(),
            index=0,
        )
        steps_df = read_df(
            """
            SELECT step_order, step_name, status, duration_sec, return_code,
                   command, stdout_tail, stderr_tail
            FROM ops_step_logs
            WHERE run_id = ?
            ORDER BY step_order
            """,
            params=[selected_run],
        )
        for _, srow in steps_df.iterrows():
            icon = "✅" if srow["status"] == "SUCCESS" else "❌"
            with st.expander(
                f"{icon} Step {int(srow['step_order'])}: {srow['step_name']} "
                f"({srow['status']}, {float(srow['duration_sec']):.2f}s)",
                expanded=(srow["status"] != "SUCCESS"),
            ):
                st.code(str(srow["command"]), language="bash")
                if srow["stdout_tail"]:
                    st.markdown("**stdout**")
                    st.code(str(srow["stdout_tail"]), language="text")
                if srow["stderr_tail"]:
                    st.markdown("**stderr**")
                    st.code(str(srow["stderr_tail"]), language="text")

with right:
    st.subheader("Warehouse Table Health (`hc.duckdb`)")
    if tables_df is None or tables_df.empty:
        st.info("No warehouse tables yet.")
    else:
        st.dataframe(tables_df, width="stretch", hide_index=True)
