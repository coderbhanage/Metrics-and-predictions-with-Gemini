"""Reproducible preprocessing for NSCLC survival analysis (zero train/test leakage)."""

from pathlib import Path
from typing import Dict, Tuple

import duckdb
import pandas as pd
from sklearn.model_selection import train_test_split

REPO_ROOT = Path(__file__).resolve().parents[3]
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"

FEATURE_COLUMNS = [
    "age",
    "clinical_t_stage",
    "clinical_n_stage",
    "clinical_m_stage",
    "overall_stage",
    "histology",
    "gender",
]
NUMERIC_FEATURES = ["age"]
CATEGORICAL_FEATURES = [c for c in FEATURE_COLUMNS if c not in NUMERIC_FEATURES]


def load_governed_cohort(db_path: Path = DB_PATH) -> pd.DataFrame:
    """Read governed sv_nsclc_cohort mart from DuckDB (read-only)."""
    with duckdb.connect(str(db_path), read_only=True) as con:
        df = con.execute("SELECT * FROM sv_nsclc_cohort").fetchdf()
    return df


def split_and_impute(
    df: pd.DataFrame,
    test_size: float = 0.20,
    random_state: int = 123,
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, object]]:
    """Seeded 80/20 stratified split with median/mode imputation fit ONLY on training rows."""
    analysis_df = df.dropna(subset=["duration", "event"]).copy()
    analysis_df["duration"] = pd.to_numeric(analysis_df["duration"], errors="coerce")
    analysis_df["event"] = pd.to_numeric(analysis_df["event"], errors="coerce").astype(int)

    stratify_col = analysis_df["event"] if analysis_df["event"].nunique() > 1 else None
    train_raw, test_raw = train_test_split(
        analysis_df,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify_col,
    )

    # Fit imputation statistics strictly on training rows to avoid data leakage.
    imputation_values: Dict[str, object] = {}
    for col in NUMERIC_FEATURES:
        imputation_values[col] = float(train_raw[col].median())
    for col in CATEGORICAL_FEATURES:
        modes = train_raw[col].dropna().mode()
        imputation_values[col] = modes.iloc[0] if not modes.empty else "Unknown"

    def _apply(frame: pd.DataFrame) -> pd.DataFrame:
        out = frame.copy()
        for col, val in imputation_values.items():
            out[col] = out[col].fillna(val)
        for col in CATEGORICAL_FEATURES:
            out[col] = out[col].astype(str)
        out["age_bucket"] = pd.cut(
            out["age"],
            bins=[0, 40, 60, 80, 120],
            labels=["20-40", "40-60", "60-80", "80+"],
            include_lowest=True,
        ).astype(str)
        return out

    train_model = _apply(train_raw)
    test_model = _apply(test_raw)
    return train_model, test_model, imputation_values
