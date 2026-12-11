"""Load Kaggle hospital operations analytics CSV into DuckDB table raw_hospital_ops."""

from pathlib import Path
import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = (
    REPO_ROOT
    / "use-cases"
    / "hospital-ops-analytics"
    / "data"
    / "raw"
    / "healthcare_patient_analytics_seaborn.csv"
)
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"

REQUIRED_COLUMNS = [
    "patient_id",
    "visit_date",
    "age_group",
    "gender",
    "region",
    "department",
    "treatment_type",
    "visit_type",
    "length_of_stay_days",
    "treatment_cost",
    "recovery_score",
    "readmission_risk",
]


def load_hospital_ops() -> int:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Hospital ops CSV not found at {CSV_PATH}. "
            "Run `python hc-data/loaders/fetch_public_datasets.py --only hospital-ops-analytics`."
        )

    df = pd.read_csv(CSV_PATH)
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Hospital ops CSV missing required columns: {missing}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.register("ops_df", df)
        con.execute("CREATE OR REPLACE TABLE raw_hospital_ops AS SELECT * FROM ops_df")
        row_count = int(con.execute("SELECT COUNT(*) FROM raw_hospital_ops").fetchone()[0])

    print(f"[hc-data] Loaded raw_hospital_ops: {row_count:,} rows -> {DB_PATH.name}")
    return row_count


if __name__ == "__main__":
    load_hospital_ops()
