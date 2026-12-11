"""Load Kaggle 30k hospital readmission CSV into DuckDB table raw_readmission_30k."""

from pathlib import Path
import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = (
    REPO_ROOT
    / "use-cases"
    / "hospital-readmission-30k"
    / "data"
    / "raw"
    / "hospital_readmissions_30k.csv"
)
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"

REQUIRED_COLUMNS = [
    "patient_id",
    "age",
    "gender",
    "blood_pressure",
    "cholesterol",
    "bmi",
    "diabetes",
    "hypertension",
    "medication_count",
    "length_of_stay",
    "discharge_destination",
    "readmitted_30_days",
]


def load_readmission_30k() -> int:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Readmission 30k CSV not found at {CSV_PATH}. "
            "Run `python hc-data/loaders/fetch_public_datasets.py --only hospital-readmission-30k`."
        )

    df = pd.read_csv(CSV_PATH)
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Readmission 30k CSV missing required columns: {missing}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.register("r30_df", df)
        con.execute("CREATE OR REPLACE TABLE raw_readmission_30k AS SELECT * FROM r30_df")
        row_count = int(con.execute("SELECT COUNT(*) FROM raw_readmission_30k").fetchone()[0])

    print(f"[hc-data] Loaded raw_readmission_30k: {row_count:,} rows -> {DB_PATH.name}")
    return row_count


if __name__ == "__main__":
    load_readmission_30k()
