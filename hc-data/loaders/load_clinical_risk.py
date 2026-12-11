"""Load Kaggle synthetic clinical tabular CSV into DuckDB table raw_clinical_risk."""

from pathlib import Path
import duckdb
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = (
    REPO_ROOT
    / "use-cases"
    / "clinical-risk-shap"
    / "data"
    / "raw"
    / "synthetic_clinical_dataset.csv"
)
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"

REQUIRED_COLUMNS = [
    "patient_id",
    "age",
    "sex",
    "bmi",
    "systolic_bp",
    "diastolic_bp",
    "glucose",
    "cholesterol",
    "creatinine",
    "diabetes",
    "hypertension",
    "diagnosis",
    "readmission_30d",
    "mortality",
]


def load_clinical_risk() -> int:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Clinical risk CSV not found at {CSV_PATH}. "
            "Run `python hc-data/loaders/fetch_public_datasets.py --only clinical-risk-shap`."
        )

    df = pd.read_csv(CSV_PATH)
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Clinical risk CSV missing required columns: {missing}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.register("cr_df", df)
        con.execute("CREATE OR REPLACE TABLE raw_clinical_risk AS SELECT * FROM cr_df")
        row_count = int(con.execute("SELECT COUNT(*) FROM raw_clinical_risk").fetchone()[0])

    print(f"[hc-data] Loaded raw_clinical_risk: {row_count:,} rows -> {DB_PATH.name}")
    return row_count


if __name__ == "__main__":
    load_clinical_risk()
