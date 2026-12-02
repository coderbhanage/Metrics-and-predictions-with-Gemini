"""Load TCIA NSCLC-Radiomics CSV into DuckDB table raw_nsclc_patients."""

from pathlib import Path
import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = (
    REPO_ROOT
    / "use-cases"
    / "nsclc-survival"
    / "data"
    / "NSCLC Radiomics Lung1.clinical-version3-Oct 2019.csv"
)
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"

REQUIRED_COLUMNS = [
    "PatientID",
    "age",
    "clinical.T.Stage",
    "Clinical.N.Stage",
    "Clinical.M.Stage",
    "Overall.Stage",
    "Histology",
    "gender",
    "Survival.time",
    "deadstatus.event",
]


def load_nsclc() -> int:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"NSCLC CSV not found at {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"NSCLC CSV missing required columns: {missing}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.register("nsclc_df", df)
        con.execute("CREATE OR REPLACE TABLE raw_nsclc_patients AS SELECT * FROM nsclc_df")
        row_count = con.execute("SELECT COUNT(*) FROM raw_nsclc_patients").fetchone()[0]

    print(f"[hc-data] Loaded raw_nsclc_patients: {row_count} rows, {df.shape[1]} columns -> {DB_PATH.name}")
    return int(row_count)


if __name__ == "__main__":
    load_nsclc()
