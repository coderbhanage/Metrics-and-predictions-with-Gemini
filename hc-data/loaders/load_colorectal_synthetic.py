"""Generate and load an experimental 5,000-row synthetic colorectal cancer screening cohort.

Decision D9: Skips 25,000 LC25000 histopathology JPEGs (~1-2 GB) and generates a deterministic
tabular screening dataset (seed=42) clearly flagged as synthetic/experimental for LightGBM + TreeSHAP.
"""

from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_CSV = (
    REPO_ROOT
    / "use-cases"
    / "colorectal-cancer-likelihood"
    / "data"
    / "raw"
    / "synthetic_colorectal_screening.csv"
)
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"


def generate_synthetic_colorectal(n_rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    age = rng.integers(35, 86, size=n_rows)
    sex = rng.choice(["female", "male"], size=n_rows, p=[0.50, 0.50])
    bmi = np.clip(rng.normal(27.5, 5.2, size=n_rows), 17.0, 48.0).round(1)
    smoking_pack_years = np.where(
        rng.random(n_rows) < 0.42,
        np.clip(rng.exponential(14.0, size=n_rows), 0.5, 65.0),
        0.0,
    ).round(1)
    family_history_crc = (rng.random(n_rows) < 0.14).astype(int)
    polyp_history = (rng.random(n_rows) < 0.18).astype(int)
    ibd_history = (rng.random(n_rows) < 0.05).astype(int)
    fit_positive = (rng.random(n_rows) < 0.16).astype(int)
    rectal_bleeding = (rng.random(n_rows) < 0.11).astype(int)
    unexplained_weight_loss = (rng.random(n_rows) < 0.08).astype(int)

    base_hb = np.where(sex == "male", 14.3, 13.0)
    hemoglobin_g_dl = np.clip(
        rng.normal(base_hb - 0.8 * fit_positive - 0.9 * rectal_bleeding, 1.3, size=n_rows),
        7.5,
        18.0,
    ).round(1)
    cea_ng_ml = np.clip(
        rng.lognormal(mean=0.75 + 0.35 * fit_positive + 0.20 * (smoking_pack_years > 15), sigma=0.55, size=n_rows),
        0.4,
        45.0,
    ).round(2)

    # Calibrated log-odds model encoding clinically grounded directional effects (~13-16% prevalence)
    logit = (
        -4.95
        + 0.042 * (age - 55)
        + 0.18 * (sex == "male").astype(float)
        + 0.035 * (bmi - 27.0)
        + 0.018 * smoking_pack_years
        + 0.85 * family_history_crc
        + 0.95 * polyp_history
        + 0.65 * ibd_history
        + 1.65 * fit_positive
        + 0.80 * rectal_bleeding
        + 0.70 * unexplained_weight_loss
        - 0.28 * (hemoglobin_g_dl - 13.5)
        + 0.16 * np.minimum(cea_ng_ml, 15.0)
        + rng.normal(0.0, 0.45, size=n_rows)
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    colorectal_cancer_flag = (rng.random(n_rows) < prob).astype(int)

    return pd.DataFrame(
        {
            "patient_id": np.arange(100001, 100001 + n_rows, dtype=int),
            "age": age,
            "sex": sex,
            "bmi": bmi,
            "smoking_pack_years": smoking_pack_years,
            "family_history_crc": family_history_crc,
            "polyp_history": polyp_history,
            "ibd_history": ibd_history,
            "fit_positive": fit_positive,
            "hemoglobin_g_dl": hemoglobin_g_dl,
            "cea_ng_ml": cea_ng_ml,
            "rectal_bleeding": rectal_bleeding,
            "unexplained_weight_loss": unexplained_weight_loss,
            "colorectal_cancer_flag": colorectal_cancer_flag,
            "is_synthetic": True,
        }
    )


def load_colorectal_synthetic() -> int:
    df = generate_synthetic_colorectal(n_rows=5000, seed=42)
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_CSV, index=False)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DB_PATH)) as con:
        con.register("crc_df", df)
        con.execute("CREATE OR REPLACE TABLE raw_colorectal_screening AS SELECT * FROM crc_df")
        row_count = int(con.execute("SELECT COUNT(*) FROM raw_colorectal_screening").fetchone()[0])

    pos_pct = 100.0 * float(df["colorectal_cancer_flag"].mean())
    print(
        f"[hc-data] Generated & loaded raw_colorectal_screening (SYNTHETIC): "
        f"{row_count:,} rows ({pos_pct:.2f}% positive) -> {DB_PATH.name}"
    )
    return row_count


if __name__ == "__main__":
    load_colorectal_synthetic()
