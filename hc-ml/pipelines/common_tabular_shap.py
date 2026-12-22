"""Shared LightGBM + TreeSHAP batch training and scoring engine (PAT-004).

Guarantees:
- Reads exclusively from governed `sv_*` DuckDB marts (read-only).
- Seeded stratified 80/20 split with preprocessing fit strictly on training rows (zero leakage).
- Honest held-out ROC-AUC & PR-AUC logged in `*_model_metadata`.
- Writes per-row probabilities (`*_inference_results`), top-5 signed TreeSHAP drivers
  (`*_inference_shap`), and global mean |SHAP| importance (`*_global_shap`) back to DuckDB.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import duckdb
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"


@dataclass(frozen=True)
class TabularPipelineSpec:
    use_case: str
    model_id: str
    mart_table: str
    id_col: str
    target_col: str
    numeric_features: List[str]
    categorical_features: List[str]
    output_prefix: str
    model_version: str = "lgbm_v1"
    test_size: float = 0.20
    random_state: int = 42
    top_k_shap: int = 5
    max_shap_rows: int = 35000


def _extract_positive_shap(raw_shap: object) -> np.ndarray:
    """Normalize SHAP TreeExplainer outputs across versions into a 2D (N, F) array."""
    if isinstance(raw_shap, list):
        arr = np.asarray(raw_shap[1] if len(raw_shap) > 1 else raw_shap[0], dtype=float)
    else:
        arr = np.asarray(raw_shap, dtype=float)
        if arr.ndim == 3:
            arr = arr[:, :, 1]
    return arr


def _risk_band(prob: np.ndarray) -> np.ndarray:
    return np.where(prob >= 0.65, "High", np.where(prob >= 0.35, "Medium", "Low"))


def run_tabular_lgbm_shap(spec: TabularPipelineSpec, db_path: Path = DB_PATH) -> dict:
    all_features = list(spec.numeric_features) + list(spec.categorical_features)
    select_cols = ", ".join([spec.id_col, spec.target_col, *all_features])

    with duckdb.connect(str(db_path), read_only=True) as con:
        df = con.execute(f"SELECT {select_cols} FROM {spec.mart_table}").fetchdf()

    df = df.dropna(subset=[spec.id_col, spec.target_col]).copy()
    y = df[spec.target_col].astype(int).values
    ids = df[spec.id_col].values

    idx_all = np.arange(len(df))
    train_idx, test_idx = train_test_split(
        idx_all,
        test_size=spec.test_size,
        random_state=spec.random_state,
        stratify=y,
    )

    # Fit numeric medians and categorical OrdinalEncoder STRICTLY on training rows.
    X_encoded = pd.DataFrame(index=df.index)
    for col in spec.numeric_features:
        vals = pd.to_numeric(df[col], errors="coerce")
        med = float(vals.iloc[train_idx].median())
        X_encoded[col] = vals.fillna(med).astype(float)

    if spec.categorical_features:
        cat_raw = df[spec.categorical_features].fillna("Missing").astype(str)
        encoder = OrdinalEncoder(
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        )
        encoder.fit(cat_raw.iloc[train_idx])
        cat_enc = encoder.transform(cat_raw)
        for j, col in enumerate(spec.categorical_features):
            X_encoded[col] = cat_enc[:, j].astype(float)

    X_train = X_encoded.iloc[train_idx]
    y_train = y[train_idx]
    X_test = X_encoded.iloc[test_idx]
    y_test = y[test_idx]

    model = LGBMClassifier(
        n_estimators=150,
        learning_rate=0.05,
        num_leaves=31,
        min_child_samples=30,
        subsample=0.8,
        colsample_bytree=0.8,
        class_weight="balanced",
        random_state=spec.random_state,
        n_jobs=-1,
        verbose=-1,
    )
    model.fit(X_train, y_train)

    test_probs = model.predict_proba(X_test)[:, 1]
    train_probs = model.predict_proba(X_train)[:, 1]
    all_probs = model.predict_proba(X_encoded)[:, 1]

    train_roc_auc = float(roc_auc_score(y_train, train_probs))
    test_roc_auc = float(roc_auc_score(y_test, test_probs))
    test_pr_auc = float(average_precision_score(y_test, test_probs))
    pos_rate = float(y.mean())

    split_labels = np.full(len(df), "train", dtype=object)
    split_labels[test_idx] = "test"
    scored_at = datetime.now(timezone.utc).isoformat()

    results_df = pd.DataFrame(
        {
            spec.id_col: ids,
            "split": split_labels,
            "actual_label": y,
            "predicted_prob": np.round(all_probs, 6),
            "risk_band": _risk_band(all_probs),
            "model_version": spec.model_version,
            "scored_at": scored_at,
        }
    )

    # TreeSHAP scoring: full cohort when <= max_shap_rows, else full held-out test set.
    if len(df) <= spec.max_shap_rows:
        shap_indices = idx_all
        shap_scope = "full_cohort"
    else:
        shap_indices = test_idx
        shap_scope = "held_out_test_set"

    explainer = shap.TreeExplainer(model)
    X_shap = X_encoded.iloc[shap_indices]
    shap_matrix = _extract_positive_shap(explainer.shap_values(X_shap))

    # Vectorized top-K extraction per row for speed
    k = min(spec.top_k_shap, len(all_features))
    abs_shap = np.abs(shap_matrix)
    top_idx = np.argsort(-abs_shap, axis=1)[:, :k]

    n_shap = len(shap_indices)
    row_rep = np.repeat(ids[shap_indices], k)
    ranks = np.tile(np.arange(1, k + 1, dtype=int), n_shap)
    flat_feat_idx = top_idx.ravel()
    feat_names_arr = np.asarray(all_features, dtype=object)[flat_feat_idx]
    row_arange = np.repeat(np.arange(n_shap), k)
    top_vals = shap_matrix[row_arange, flat_feat_idx]

    shap_df = pd.DataFrame(
        {
            spec.id_col: row_rep,
            "feature": feat_names_arr,
            "shap_value": np.round(top_vals, 6),
            "abs_shap": np.round(np.abs(top_vals), 6),
            "rank": ranks,
        }
    )

    global_shap_df = (
        pd.DataFrame(
            {
                "feature": all_features,
                "mean_abs_shap": np.round(abs_shap.mean(axis=0), 6),
                "mean_signed_shap": np.round(shap_matrix.mean(axis=0), 6),
            }
        )
        .sort_values("mean_abs_shap", ascending=False)
        .reset_index(drop=True)
    )
    global_shap_df["rank"] = np.arange(1, len(global_shap_df) + 1, dtype=int)

    meta_df = pd.DataFrame(
        [
            {
                "use_case": spec.use_case,
                "model_id": spec.model_id,
                "model_version": spec.model_version,
                "mart_table": spec.mart_table,
                "target_col": spec.target_col,
                "run_at": scored_at,
                "total_rows": int(len(df)),
                "train_rows": int(len(train_idx)),
                "test_rows": int(len(test_idx)),
                "positive_rate": round(pos_rate, 4),
                "train_roc_auc": round(train_roc_auc, 4),
                "test_roc_auc": round(test_roc_auc, 4),
                "test_pr_auc": round(test_pr_auc, 4),
                "shap_scope": shap_scope,
                "shap_scored_rows": int(n_shap),
                "n_features": int(len(all_features)),
                "top_driver": str(global_shap_df.iloc[0]["feature"]),
            }
        ]
    )

    out_tables = {
        f"{spec.output_prefix}_inference_results": results_df,
        f"{spec.output_prefix}_inference_shap": shap_df,
        f"{spec.output_prefix}_global_shap": global_shap_df,
        f"{spec.output_prefix}_model_metadata": meta_df,
    }

    with duckdb.connect(str(db_path)) as con:
        for tname, tdf in out_tables.items():
            con.register("tmp_df", tdf)
            con.execute(f"CREATE OR REPLACE TABLE {tname} AS SELECT * FROM tmp_df")
            con.unregister("tmp_df")

    summary = meta_df.iloc[0].to_dict()
    print(
        f"[hc-ml] {spec.use_case} ({spec.model_id}) | rows={len(df):,} | "
        f"pos={100*pos_rate:.2f}% | test ROC-AUC={test_roc_auc:.4f} | "
        f"test PR-AUC={test_pr_auc:.4f} | top SHAP={summary['top_driver']} | "
        f"SHAP rows={n_shap:,} ({shap_scope})"
    )
    return summary
