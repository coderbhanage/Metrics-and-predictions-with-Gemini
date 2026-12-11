"""Load UCI Diabetes 130-US Hospitals CSV into DuckDB table raw_inpatient_encounters."""

from pathlib import Path
import duckdb

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = REPO_ROOT / "use-cases" / "inpatient-plos" / "data" / "raw" / "diabetic_data.csv"
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"


def load_inpatient() -> int:
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"UCI Diabetes CSV not found at {CSV_PATH}. "
            "Run `python hc-data/loaders/fetch_public_datasets.py --only uci` first."
        )

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.execute(
            """
            CREATE OR REPLACE TABLE raw_inpatient_encounters AS
            SELECT * FROM read_csv_auto(?, nullstr='?', all_varchar=false, sample_size=-1)
            """,
            [str(CSV_PATH)],
        )
        row_count = int(con.execute("SELECT COUNT(*) FROM raw_inpatient_encounters").fetchone()[0])

    print(f"[hc-data] Loaded raw_inpatient_encounters: {row_count:,} rows -> {DB_PATH.name}")
    return row_count


if __name__ == "__main__":
    load_inpatient()
