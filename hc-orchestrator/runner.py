"""Lightweight pipeline orchestrator CLI for Healthcare Metrics & Predictions Platform."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time
import uuid

import yaml

ORCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = ORCH_DIR.parent
if str(ORCH_DIR) not in sys.path:
    sys.path.insert(0, str(ORCH_DIR))

from db_ops import (
    ensure_ops_tables,
    record_run_finish,
    record_run_start,
    record_step_result,
)

PIPELINES_CONFIG = ORCH_DIR / "pipelines.yml"


def _utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _resolve_executables() -> tuple[str, str]:
    venv_bin = REPO_ROOT / ".venv" / "bin"
    python_bin = str(venv_bin / "python") if (venv_bin / "python").exists() else sys.executable
    dbt_bin = str(venv_bin / "dbt") if (venv_bin / "dbt").exists() else "dbt"
    return python_bin, dbt_bin


def load_pipelines() -> dict:
    with open(PIPELINES_CONFIG, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)["pipelines"]


def run_pipeline(use_case: str, triggered_by: str = "cli") -> tuple[str, bool]:
    pipelines = load_pipelines()
    if use_case not in pipelines:
        raise ValueError(f"Unknown use case '{use_case}'. Available: {list(pipelines.keys())}")

    cfg = pipelines[use_case]
    steps = cfg.get("steps", [])
    if cfg.get("status") != "active" or not steps:
        raise RuntimeError(
            f"Use case '{use_case}' is not active yet (status={cfg.get('status')})."
        )

    ensure_ops_tables()
    python_bin, dbt_bin = _resolve_executables()
    run_id = f"{use_case}-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    run_start_ts = _utc_now_str()
    run_t0 = time.perf_counter()

    record_run_start(run_id, use_case, triggered_by, run_start_ts, len(steps))
    print(f"[orchestrator] Starting run {run_id} ({use_case}, {len(steps)} steps)")

    steps_completed = 0
    error_message = None
    overall_ok = True

    for idx, step in enumerate(steps, start=1):
        step_name = step["name"]
        step_cwd = (REPO_ROOT / step.get("cwd", ".")).resolve()
        cmd = [
            token.format(python=python_bin, dbt=dbt_bin)
            for token in step["cmd"]
        ]
        cmd_display = " ".join(cmd)

        step_start_ts = _utc_now_str()
        step_t0 = time.perf_counter()
        print(f"  [{idx}/{len(steps)}] {step_name} ...")

        proc = subprocess.run(
            cmd,
            cwd=str(step_cwd),
            capture_output=True,
            text=True,
        )
        step_dur = round(time.perf_counter() - step_t0, 3)
        step_end_ts = _utc_now_str()
        step_status = "SUCCESS" if proc.returncode == 0 else "FAILED"

        record_step_result(
            run_id=run_id,
            step_order=idx,
            step_name=step_name,
            command=cmd_display,
            status=step_status,
            started_at=step_start_ts,
            finished_at=step_end_ts,
            duration_sec=step_dur,
            return_code=proc.returncode,
            stdout_tail=(proc.stdout or "")[-4000:],
            stderr_tail=(proc.stderr or "")[-4000:],
        )

        if proc.returncode == 0:
            steps_completed += 1
            print(f"    -> SUCCESS ({step_dur:.2f}s)")
        else:
            overall_ok = False
            error_message = f"Step {idx} ({step_name}) failed with exit code {proc.returncode}"
            print(f"    -> FAILED ({step_dur:.2f}s): {error_message}")
            if proc.stderr:
                print(proc.stderr[-1000:])
            break

    total_dur = round(time.perf_counter() - run_t0, 3)
    final_status = "SUCCESS" if overall_ok else "FAILED"
    record_run_finish(
        run_id=run_id,
        status=final_status,
        finished_at=_utc_now_str(),
        duration_sec=total_dur,
        steps_completed=steps_completed,
        error_message=error_message,
    )
    print(f"[orchestrator] Finished run {run_id}: {final_status} in {total_dur:.2f}s")
    return run_id, overall_ok


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a healthcare platform pipeline.")
    parser.add_argument("--use-case", required=True, help="Use-case pipeline key in pipelines.yml")
    parser.add_argument("--triggered-by", default="cli", help="Origin of trigger (cli, ops_ui)")
    args = parser.parse_args()

    _, ok = run_pipeline(args.use_case, triggered_by=args.triggered_by)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
