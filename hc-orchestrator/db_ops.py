"""DuckDB metadata table helpers for lightweight job monitoring."""

from pathlib import Path
from typing import Optional
import duckdb

REPO_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"


def ensure_ops_tables(db_path: Path = DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS ops_pipeline_runs (
                run_id VARCHAR PRIMARY KEY,
                use_case VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                triggered_by VARCHAR NOT NULL,
                started_at TIMESTAMP NOT NULL,
                finished_at TIMESTAMP,
                duration_sec DOUBLE,
                steps_completed INTEGER,
                steps_total INTEGER,
                error_message VARCHAR
            )
            """
        )
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS ops_step_logs (
                run_id VARCHAR NOT NULL,
                step_order INTEGER NOT NULL,
                step_name VARCHAR NOT NULL,
                command VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                started_at TIMESTAMP NOT NULL,
                finished_at TIMESTAMP,
                duration_sec DOUBLE,
                return_code INTEGER,
                stdout_tail VARCHAR,
                stderr_tail VARCHAR
            )
            """
        )


def record_run_start(
    run_id: str,
    use_case: str,
    triggered_by: str,
    started_at: str,
    steps_total: int,
    db_path: Path = DB_PATH,
) -> None:
    with duckdb.connect(str(db_path)) as con:
        con.execute(
            """
            INSERT INTO ops_pipeline_runs
            (run_id, use_case, status, triggered_by, started_at, steps_completed, steps_total)
            VALUES (?, ?, 'RUNNING', ?, ?, 0, ?)
            """,
            [run_id, use_case, triggered_by, started_at, steps_total],
        )


def record_step_result(
    run_id: str,
    step_order: int,
    step_name: str,
    command: str,
    status: str,
    started_at: str,
    finished_at: str,
    duration_sec: float,
    return_code: int,
    stdout_tail: str,
    stderr_tail: str,
    db_path: Path = DB_PATH,
) -> None:
    with duckdb.connect(str(db_path)) as con:
        con.execute(
            """
            INSERT INTO ops_step_logs
            (run_id, step_order, step_name, command, status, started_at, finished_at,
             duration_sec, return_code, stdout_tail, stderr_tail)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                run_id,
                step_order,
                step_name,
                command,
                status,
                started_at,
                finished_at,
                duration_sec,
                return_code,
                stdout_tail,
                stderr_tail,
            ],
        )


def record_run_finish(
    run_id: str,
    status: str,
    finished_at: str,
    duration_sec: float,
    steps_completed: int,
    error_message: Optional[str] = None,
    db_path: Path = DB_PATH,
) -> None:
    with duckdb.connect(str(db_path)) as con:
        con.execute(
            """
            UPDATE ops_pipeline_runs
            SET status = ?, finished_at = ?, duration_sec = ?,
                steps_completed = ?, error_message = ?
            WHERE run_id = ?
            """,
            [status, finished_at, duration_sec, steps_completed, error_message, run_id],
        )
