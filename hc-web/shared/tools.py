"""Guardrailed, allow-listed tool functions (no free-form SQL; small groups suppressed)."""

import pandas as pd
from .db import read_df, table_exists

SMALL_GROUP_MIN = 10

ALLOWED_NSCLC_GROUP_BY = {
    "overall_stage": "overall_stage",
    "histology": "histology",
    "gender": "gender",
    "age_bucket": "age_bucket",
}


def get_nsclc_kpi(group_by: str, min_group_size: int = SMALL_GROUP_MIN) -> pd.DataFrame:
    """Return governed NSCLC cohort KPIs grouped by an allow-listed dimension."""
    if group_by not in ALLOWED_NSCLC_GROUP_BY:
        raise ValueError(
            f"Unsupported group_by '{group_by}'. Allowed: {sorted(ALLOWED_NSCLC_GROUP_BY)}"
        )
    if not table_exists("sv_nsclc_cohort"):
        return pd.DataFrame()

    col = ALLOWED_NSCLC_GROUP_BY[group_by]
    sql = f"""
        SELECT
            COALESCE(CAST({col} AS VARCHAR), 'Missing') AS group_value,
            COUNT(*) AS patient_count,
            ROUND(100.0 * AVG(event), 1) AS death_rate_pct,
            ROUND(MEDIAN(duration), 1) AS median_followup_days
        FROM sv_nsclc_cohort
        GROUP BY 1
        HAVING COUNT(*) >= ?
        ORDER BY patient_count DESC
    """
    return read_df(sql, params=[int(min_group_size)])
