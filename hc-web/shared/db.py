"""Short-lived read-only DuckDB helpers to prevent database locks with orchestrator runs."""

from pathlib import Path
from typing import Any, Optional, Sequence

import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"


def db_exists(db_path: Path = DB_PATH) -> bool:
    return db_path.exists()


def read_df(
    sql: str,
    params: Optional[Sequence[Any]] = None,
    db_path: Path = DB_PATH,
) -> pd.DataFrame:
    """Open a read-only connection, run a parameterized query, and close immediately."""
    if not db_path.exists():
        return pd.DataFrame()
    with duckdb.connect(str(db_path), read_only=True) as con:
        if params is not None:
            return con.execute(sql, list(params)).fetchdf()
        return con.execute(sql).fetchdf()


def table_exists(table_name: str, db_path: Path = DB_PATH) -> bool:
    if not db_path.exists():
        return False
    df = read_df(
        """
        SELECT COUNT(*) AS n
        FROM information_schema.tables
        WHERE table_schema = 'main' AND table_name = ?
        """,
        params=[table_name],
        db_path=db_path,
    )
    return bool(not df.empty and int(df.iloc[0]["n"]) > 0)


def list_warehouse_tables(db_path: Path = DB_PATH) -> pd.DataFrame:
    """List all tables and views in warehouse/hc.duckdb with exact row counts."""
    if not db_path.exists():
        return pd.DataFrame(columns=["table_name", "table_type", "row_count"])
    with duckdb.connect(str(db_path), read_only=True) as con:
        meta = con.execute(
            """
            SELECT table_name, table_type
            FROM information_schema.tables
            WHERE table_schema = 'main'
            ORDER BY table_name
            """
        ).fetchdf()
        rows = []
        for _, row in meta.iterrows():
            tname = str(row["table_name"])
            ttype = str(row["table_type"])
            # table_name comes strictly from DuckDB's own information_schema catalog
            quoted = '"' + tname.replace('"', '""') + '"'
            cnt = int(con.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
            rows.append({"table_name": tname, "table_type": ttype, "row_count": cnt})
        return pd.DataFrame(rows)
