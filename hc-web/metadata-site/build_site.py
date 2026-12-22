"""Static Metadata, Data Dictionary, Table Relations & Knowledge Base Website Generator.

Reads live schema/row counts/metrics from `warehouse/hc.duckdb` (short-lived read-only),
dbt descriptions/tests from `hc-data/models/marts/schema.yml`, and YAML frontmatter from
`docs/01-ideas..05-patterns`, then writes a self-contained static site to:
    hc-web/metadata-site/index.html
"""

from datetime import datetime, timezone
import html
import json
from pathlib import Path
import re
from typing import Any, Dict, List

import duckdb
import yaml

SITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SITE_DIR.parents[1]
DB_PATH = REPO_ROOT / "warehouse" / "hc.duckdb"
DBT_SCHEMA_PATH = REPO_ROOT / "hc-data" / "models" / "marts" / "schema.yml"
DOCS_DIR = REPO_ROOT / "docs"
OUTPUT_HTML = SITE_DIR / "index.html"

TABLE_RELATIONS = [
    ("raw_nsclc_patients", "stg_nsclc_patients", "PatientID -> patient_id", "1:1", "Raw -> Staging (NSCLC)"),
    ("stg_nsclc_patients", "sv_nsclc_cohort", "patient_id", "1:1", "Staging -> Governed Mart (MET-001)"),
    ("sv_nsclc_cohort", "nsclc_predictions", "patient_id", "1:0..1", "Mart -> Held-Out Survival Predictions (MOD-001)"),
    ("raw_inpatient_encounters", "stg_inpatient_encounters", "encounter_id", "1:1", "Raw -> Staging (UCI Diabetes)"),
    ("stg_inpatient_encounters", "sv_inpatient_admissions", "encounter_id", "1:1", "Staging -> Governed Mart (MET-002)"),
    ("sv_inpatient_admissions", "plos_inference_results", "encounter_id", "1:1", "Mart -> PLOS Risk Scores (MOD-002)"),
    ("plos_inference_results", "plos_inference_shap", "encounter_id", "1:5", "Risk Score -> Top-5 TreeSHAP Drivers"),
    ("raw_clinical_risk", "stg_clinical_risk", "patient_id", "1:1", "Raw -> Staging (10k Clinical)"),
    ("stg_clinical_risk", "sv_clinical_risk_cohort", "patient_id", "1:1", "Staging -> Governed Mart (MET-003)"),
    ("sv_clinical_risk_cohort", "clinical_risk_inference_results", "patient_id", "1:1", "Mart -> 30d Readmission Scores (MOD-003)"),
    ("clinical_risk_inference_results", "clinical_risk_inference_shap", "patient_id", "1:5", "Risk Score -> Top-5 TreeSHAP Drivers"),
    ("raw_readmission_30k", "stg_readmission_30k", "patient_id", "1:1", "Raw -> Staging (30k Readmission)"),
    ("stg_readmission_30k", "sv_readmission_30k_cohort", "patient_id", "1:1", "Staging -> Governed Mart (MET-004)"),
    ("sv_readmission_30k_cohort", "readmission_30k_inference_results", "patient_id", "1:1", "Mart -> 30d Readmission Scores (MOD-004)"),
    ("readmission_30k_inference_results", "readmission_30k_inference_shap", "patient_id", "1:5", "Risk Score -> Top-5 TreeSHAP Drivers"),
    ("raw_hospital_ops", "stg_hospital_ops", "patient_id", "1:1", "Raw -> Staging (5k Hospital Ops)"),
    ("stg_hospital_ops", "sv_hospital_ops_visits", "patient_id", "1:1", "Staging -> Governed KPI Mart (MET-005)"),
    ("raw_colorectal_screening", "stg_colorectal_screening", "patient_id", "1:1", "Raw -> Staging (Experimental Synthetic)"),
    ("stg_colorectal_screening", "sv_colorectal_screening", "patient_id", "1:1", "Staging -> Governed Mart (MET-006)"),
    ("sv_colorectal_screening", "colorectal_inference_results", "patient_id", "1:1", "Mart -> Colorectal Risk Scores (MOD-005)"),
    ("colorectal_inference_results", "colorectal_inference_shap", "patient_id", "1:5", "Risk Score -> Top-5 TreeSHAP Drivers"),
    ("ops_pipeline_runs", "ops_step_logs", "run_id", "1:N", "Orchestrator Run -> Step Execution Logs"),
]


def classify_layer(table_name: str) -> str:
    if table_name.startswith("raw_"):
        return "RAW"
    if table_name.startswith("stg_"):
        return "STAGING"
    if table_name.startswith("sv_"):
        return "SEMANTIC MART"
    if table_name.startswith("ops_"):
        return "ORCHESTRATOR OPS"
    if "shap" in table_name:
        return "SHAP EXPLAINABILITY"
    if "metadata" in table_name:
        return "MODEL METADATA"
    return "ML INFERENCE"


def load_dbt_metadata() -> Dict[str, Any]:
    if not DBT_SCHEMA_PATH.exists():
        return {}
    raw = yaml.safe_load(DBT_SCHEMA_PATH.read_text(encoding="utf-8")) or {}
    out: Dict[str, Any] = {}
    for model in raw.get("models", []):
        mname = model["name"]
        col_tests: Dict[str, List[str]] = {}
        for col in model.get("columns", []):
            tests = []
            for t in col.get("tests", []):
                if isinstance(t, str):
                    tests.append(t)
                elif isinstance(t, dict):
                    tests.extend(list(t.keys()))
            col_tests[col["name"]] = tests
        out[mname] = {
            "description": model.get("description", ""),
            "column_tests": col_tests,
        }
    return out


def parse_kb_docs() -> List[Dict[str, Any]]:
    kb_items: List[Dict[str, Any]] = []
    kb_folders = ["01-ideas", "02-projects", "03-metrics", "04-predictions", "05-patterns"]
    fm_re = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)

    for folder in kb_folders:
        base = DOCS_DIR / folder
        if not base.exists():
            continue
        for md in sorted(base.rglob("*.md")):
            text = md.read_text(encoding="utf-8")
            m = fm_re.match(text)
            if not m:
                continue
            meta = yaml.safe_load(m.group(1)) or {}
            body = m.group(2).strip()
            title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
            title = title_match.group(1).strip() if title_match else md.stem
            # Skip nested architecture/decisions sub-docs in top cards to keep index clean
            if str(meta.get("id", "")).endswith(("-ARCH", "-DEC")):
                continue
            kb_items.append(
                {
                    "id": str(meta.get("id", md.stem)),
                    "type": str(meta.get("type", folder)),
                    "status": str(meta.get("status", "unknown")),
                    "title": title,
                    "path": str(md.relative_to(REPO_ROOT)),
                    "related_metrics": meta.get("related_metrics") or [],
                    "related_predictions": meta.get("related_predictions") or [],
                    "related_projects": meta.get("related_projects") or [],
                    "code_refs": meta.get("code_refs") or [],
                }
            )
    return kb_items


def extract_warehouse_metadata(dbt_meta: Dict[str, Any]) -> Dict[str, Any]:
    tables: List[Dict[str, Any]] = []
    model_cards: List[Dict[str, Any]] = []
    global_shap: Dict[str, List[Dict[str, Any]]] = {}
    recent_runs: List[Dict[str, Any]] = []

    if not DB_PATH.exists():
        return {"tables": tables, "model_cards": model_cards, "global_shap": global_shap, "recent_runs": recent_runs}

    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        tbl_rows = con.execute(
            """
            SELECT table_name, table_type
            FROM information_schema.tables
            WHERE table_schema = 'main'
            ORDER BY table_name
            """
        ).fetchall()

        for tname, ttype in tbl_rows:
            quoted = '"' + tname.replace('"', '""') + '"'
            row_count = int(con.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
            col_rows = con.execute(
                """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'main' AND table_name = ?
                ORDER BY ordinal_position
                """,
                [tname],
            ).fetchall()

            dinfo = dbt_meta.get(tname, {})
            col_tests_map = dinfo.get("column_tests", {})
            cols = [
                {
                    "name": c[0],
                    "dtype": c[1],
                    "nullable": c[2],
                    "tests": col_tests_map.get(c[0], []),
                }
                for c in col_rows
            ]
            tables.append(
                {
                    "name": tname,
                    "type": ttype,
                    "layer": classify_layer(tname),
                    "row_count": row_count,
                    "description": dinfo.get("description", ""),
                    "columns": cols,
                }
            )

        existing_names = {t["name"] for t in tables}

        # Pull tabular model metadata + global SHAP
        for prefix in ["plos", "clinical_risk", "readmission_30k", "colorectal"]:
            m_tbl = f"{prefix}_model_metadata"
            g_tbl = f"{prefix}_global_shap"
            if m_tbl in existing_names:
                row = con.execute(f"SELECT * FROM {m_tbl} LIMIT 1").fetchdf().iloc[0].to_dict()
                model_cards.append({k: (v.item() if hasattr(v, "item") else v) for k, v in row.items()})
            if g_tbl in existing_names:
                gdf = con.execute(f"SELECT feature, mean_abs_shap, mean_signed_shap, rank FROM {g_tbl} ORDER BY rank LIMIT 8").fetchdf()
                global_shap[prefix] = gdf.to_dict(orient="records")

        # Pull NSCLC survival metadata
        if "nsclc_model_metadata" in existing_names:
            nrow = con.execute("SELECT * FROM nsclc_model_metadata LIMIT 1").fetchdf().iloc[0].to_dict()
            model_cards.insert(
                0,
                {
                    "use_case": "nsclc_survival",
                    "model_id": "MOD-001",
                    "model_version": f"cox_ph + {nrow.get('best_aft_model', 'AFT')}",
                    "mart_table": "sv_nsclc_cohort",
                    "target_col": "duration + event",
                    "run_at": str(nrow.get("run_at", "")),
                    "total_rows": int(nrow.get("total_rows", 0)),
                    "train_rows": int(nrow.get("train_rows", 0)),
                    "test_rows": int(nrow.get("test_rows", 0)),
                    "positive_rate": float(nrow.get("train_event_rate", 0.0)),
                    "train_roc_auc": float(nrow.get("cox_train_c_index", 0.0)),
                    "test_roc_auc": float(nrow.get("cox_test_c_index", 0.0)),
                    "test_pr_auc": float(nrow.get("best_aft_c_index", 0.0)),
                    "shap_scope": "HR + KM + AFT quantiles",
                    "shap_scored_rows": int(nrow.get("test_rows", 0)),
                    "n_features": 7,
                    "top_driver": "See Cox Hazard Ratios (Metric = C-Index)",
                },
            )

        if "ops_pipeline_runs" in existing_names:
            rdf = con.execute(
                """
                SELECT run_id, use_case, status, triggered_by,
                       CAST(started_at AS VARCHAR) AS started_at,
                       duration_sec, steps_completed, steps_total
                FROM ops_pipeline_runs
                ORDER BY started_at DESC
                LIMIT 12
                """
            ).fetchdf()
            recent_runs = rdf.to_dict(orient="records")

    return {
        "tables": tables,
        "model_cards": model_cards,
        "global_shap": global_shap,
        "recent_runs": recent_runs,
    }


def build_static_site() -> Path:
    dbt_meta = load_dbt_metadata()
    kb_items = parse_kb_docs()
    wh = extract_warehouse_metadata(dbt_meta)

    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "tables": wh["tables"],
        "relations": [
            {
                "from": r[0],
                "to": r[1],
                "join_key": r[2],
                "cardinality": r[3],
                "description": r[4],
            }
            for r in TABLE_RELATIONS
        ],
        "model_cards": wh["model_cards"],
        "global_shap": wh["global_shap"],
        "recent_runs": wh["recent_runs"],
        "kb_items": kb_items,
    }

    total_tables = len(payload["tables"])
    total_cols = sum(len(t["columns"]) for t in payload["tables"])
    mart_count = sum(1 for t in payload["tables"] if t["layer"] == "SEMANTIC MART")
    model_count = len(payload["model_cards"])
    kb_count = len(payload["kb_items"])

    json_blob = json.dumps(payload, default=str).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Healthcare Metrics & Predictions — Data Metadata & Lineage Portal</title>
  <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
  <style>
    :root {{
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-alt: #26334a;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --green: #34d399;
      --amber: #fbbf24;
      --rose: #fb7185;
      --purple: #a78bfa;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg); color: var(--text); line-height: 1.5;
    }}
    header {{
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      border-bottom: 1px solid var(--border); padding: 24px 32px;
    }}
    header h1 {{ margin: 0 0 6px 0; font-size: 1.65rem; }}
    header p {{ margin: 0; color: var(--muted); font-size: 0.95rem; }}
    .banner {{
      background: rgba(251, 191, 36, 0.14); border: 1px solid rgba(251, 191, 36, 0.45);
      color: #fde68a; padding: 10px 16px; border-radius: 8px; margin-top: 14px; font-size: 0.88rem;
    }}
    .container {{ max-width: 1320px; margin: 0 auto; padding: 24px 32px 64px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 24px; }}
    .kpi {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px;
    }}
    .kpi .label {{ color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi .value {{ font-size: 1.8rem; font-weight: 700; color: var(--accent); margin-top: 4px; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 22px; }}
    .tab-btn {{
      background: var(--surface); color: var(--muted); border: 1px solid var(--border);
      padding: 9px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: 0.9rem;
    }}
    .tab-btn.active {{ background: var(--accent); color: #0f172a; border-color: var(--accent); }}
    .panel {{ display: none; }}
    .panel.active {{ display: block; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; }}
    input[type="search"], select {{
      background: var(--surface); color: var(--text); border: 1px solid var(--border);
      padding: 9px 12px; border-radius: 8px; font-size: 0.9rem; min-width: 220px;
    }}
    .card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 16px 18px; margin-bottom: 14px;
    }}
    .card-head {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; cursor: pointer; }}
    .badge {{
      display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 0.74rem; font-weight: 700;
      letter-spacing: 0.03em; margin-right: 6px;
    }}
    .b-raw {{ background: rgba(148,163,184,0.2); color: #cbd5e1; }}
    .b-stg {{ background: rgba(56,189,248,0.18); color: #7dd3fc; }}
    .b-mart {{ background: rgba(52,211,153,0.2); color: #6ee7b7; }}
    .b-ml {{ background: rgba(167,139,250,0.22); color: #ddd6fe; }}
    .b-shap {{ background: rgba(251,113,133,0.2); color: #fda4af; }}
    .b-ops {{ background: rgba(251,191,36,0.2); color: #fde68a; }}
    .b-test {{ background: rgba(52,211,153,0.14); color: #a7f3d0; border: 1px solid rgba(52,211,153,0.35); }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.88rem; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    th {{ color: var(--muted); font-weight: 600; background: var(--surface-alt); }}
    code {{ background: rgba(15,23,42,0.7); padding: 2px 6px; border-radius: 4px; font-size: 0.84em; color: #bae6fd; }}
    .mermaid-box {{
      background: #ffffff; color: #0f172a; border-radius: 10px; padding: 18px; overflow-x: auto; margin-bottom: 18px;
    }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 14px; }}
    .muted {{ color: var(--muted); font-size: 0.85rem; }}
    .shap-bar-wrap {{ background: #0f172a; border-radius: 4px; height: 10px; width: 140px; overflow: hidden; display: inline-block; vertical-align: middle; margin-right: 6px; }}
    .shap-bar {{ background: var(--accent); height: 100%; }}
  </style>
</head>
<body>
  <header>
    <h1>Healthcare Metrics & Predictions — Static Data Metadata & Lineage Portal</h1>
    <p>Auto-generated from live <code>warehouse/hc.duckdb</code>, <code>hc-data/models/marts/schema.yml</code>, and <code>docs/</code> Knowledge Base · Built: {html.escape(payload["generated_at"])}</p>
    <div class="banner">
      <strong>Disclaimer:</strong> Demo & research platform using public, de-identified, or experimental synthetic datasets (including <code>PROJ-006</code> synthetic colorectal screening per Decision D9). <strong>Not for clinical use.</strong>
    </div>
  </header>

  <div class="container">
    <div class="kpis">
      <div class="kpi"><div class="label">Warehouse Tables & Views</div><div class="value">{total_tables}</div></div>
      <div class="kpi"><div class="label">Cataloged Columns</div><div class="value">{total_cols}</div></div>
      <div class="kpi"><div class="label">Governed Semantic Marts</div><div class="value">{mart_count}</div></div>
      <div class="kpi"><div class="label">Scored Models</div><div class="value">{model_count}</div></div>
      <div class="kpi"><div class="label">Knowledge Base Docs</div><div class="value">{kb_count}</div></div>
      <div class="kpi"><div class="label">Table Relations</div><div class="value">{len(payload["relations"])}</div></div>
    </div>

    <div class="tabs">
      <button class="tab-btn active" data-tab="lineage">1. Lineage & Architecture</button>
      <button class="tab-btn" data-tab="dictionary">2. Data Dictionary ({total_tables})</button>
      <button class="tab-btn" data-tab="relations">3. Table Relations ({len(payload["relations"])})</button>
      <button class="tab-btn" data-tab="models">4. Model Cards & SHAP ({model_count})</button>
      <button class="tab-btn" data-tab="kb">5. Knowledge Base ({kb_count})</button>
    </div>

    <section id="panel-lineage" class="panel active">
      <div class="card">
        <h3>End-to-End Table Lineage (Raw → Staging → Governed Semantic Mart → ML & TreeSHAP)</h3>
        <div class="mermaid-box">
          <pre class="mermaid">
flowchart LR
  subgraph U1["PROJ-001: NSCLC Survival"]
    R1["raw_nsclc_patients"] --> S1["stg_nsclc_patients"] --> M1["sv_nsclc_cohort (MET-001)"] --> P1["nsclc_predictions + KM/Cox/AFT (MOD-001)"]
  end
  subgraph U2["PROJ-002: Inpatient PLOS (UCI 101k)"]
    R2["raw_inpatient_encounters"] --> S2["stg_inpatient_encounters"] --> M2["sv_inpatient_admissions (MET-002)"] --> P2["plos_inference_results (MOD-002)"] --> H2["plos_inference_shap (Top-5)"]
  end
  subgraph U3["PROJ-003: Clinical Risk (10k)"]
    R3["raw_clinical_risk"] --> S3["stg_clinical_risk"] --> M3["sv_clinical_risk_cohort (MET-003)"] --> P3["clinical_risk_inference_results (MOD-003)"] --> H3["clinical_risk_inference_shap"]
  end
  subgraph U4["PROJ-004: Readmission (30k)"]
    R4["raw_readmission_30k"] --> S4["stg_readmission_30k"] --> M4["sv_readmission_30k_cohort (MET-004)"] --> P4["readmission_30k_inference_results (MOD-004)"] --> H4["readmission_30k_inference_shap"]
  end
  subgraph U5["PROJ-005: Hospital Ops (5k)"]
    R5["raw_hospital_ops"] --> S5["stg_hospital_ops"] --> M5["sv_hospital_ops_visits (MET-005)"]
  end
  subgraph U6["PROJ-006: Colorectal (Synthetic 5k)"]
    R6["raw_colorectal_screening"] --> S6["stg_colorectal_screening"] --> M6["sv_colorectal_screening (MET-006)"] --> P6["colorectal_inference_results (MOD-005)"] --> H6["colorectal_inference_shap"]
  end
  subgraph OPS["Orchestrator Metadata"]
    O1["ops_pipeline_runs"] --> O2["ops_step_logs"]
  end
          </pre>
        </div>
        <h4>Recent Orchestrator Runs Logged in DuckDB</h4>
        <div id="runs-table"></div>
      </div>
    </section>

    <section id="panel-dictionary" class="panel">
      <div class="controls">
        <input type="search" id="dict-search" placeholder="Search table or column name..." />
        <select id="layer-filter">
          <option value="ALL">All Layers</option>
          <option value="RAW">RAW</option>
          <option value="STAGING">STAGING</option>
          <option value="SEMANTIC MART">SEMANTIC MART</option>
          <option value="ML INFERENCE">ML INFERENCE</option>
          <option value="SHAP EXPLAINABILITY">SHAP EXPLAINABILITY</option>
          <option value="MODEL METADATA">MODEL METADATA</option>
          <option value="ORCHESTRATOR OPS">ORCHESTRATOR OPS</option>
        </select>
      </div>
      <div id="dict-list"></div>
    </section>

    <section id="panel-relations" class="panel">
      <div class="card">
        <h3>Explicit Table-to-Table Relations & Join Keys</h3>
        <div id="relations-table"></div>
      </div>
    </section>

    <section id="panel-models" class="panel">
      <div class="card">
        <h3>Live Model Evaluation Metrics (from DuckDB <code>*_model_metadata</code>)</h3>
        <p class="muted">Note: For <code>MOD-001</code> (Survival Analysis), Test ROC-AUC and Test PR-AUC columns display Cox Test C-Index and Best AFT Test C-Index respectively.</p>
        <div id="models-table"></div>
      </div>
      <div class="grid-2" id="shap-cards"></div>
    </section>

    <section id="panel-kb" class="panel">
      <div class="controls">
        <select id="kb-filter">
          <option value="ALL">All KB Types</option>
          <option value="project">Projects (PROJ-)</option>
          <option value="metric">Metrics (MET-)</option>
          <option value="prediction">Predictions (MOD-)</option>
          <option value="pattern">Patterns (PAT-)</option>
          <option value="idea">Ideas (IDEA-)</option>
        </select>
        <input type="search" id="kb-search" placeholder="Filter KB ID, title, or code_ref..." />
      </div>
      <div class="grid-2" id="kb-cards"></div>
    </section>
  </div>

  <script>
    const DATA = {json_blob};
    mermaid.initialize({{ startOnLoad: true, theme: "default", securityLevel: "loose" }});

    function esc(s) {{
      return String(s ?? "").replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
    }}

    function layerClass(layer) {{
      if (layer === "RAW") return "b-raw";
      if (layer === "STAGING") return "b-stg";
      if (layer === "SEMANTIC MART") return "b-mart";
      if (layer === "SHAP EXPLAINABILITY") return "b-shap";
      if (layer === "ORCHESTRATOR OPS") return "b-ops";
      return "b-ml";
    }}

    // Tabs
    document.querySelectorAll(".tab-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("panel-" + btn.dataset.tab).classList.add("active");
      }});
    }});

    // Recent runs
    const runsEl = document.getElementById("runs-table");
    if (!DATA.recent_runs.length) {{
      runsEl.innerHTML = '<p class="muted">No runs recorded yet.</p>';
    }} else {{
      runsEl.innerHTML = `<table><thead><tr><th>Run ID</th><th>Use Case</th><th>Status</th><th>Steps</th><th>Duration (s)</th><th>Started (UTC)</th></tr></thead><tbody>` +
        DATA.recent_runs.map(r => `<tr><td><code>${{esc(r.run_id)}}</code></td><td>${{esc(r.use_case)}}</td><td><span class="badge ${{r.status === 'SUCCESS' ? 'b-mart' : 'b-shap'}}">${{esc(r.status)}}</span></td><td>${{r.steps_completed}}/${{r.steps_total}}</td><td>${{Number(r.duration_sec || 0).toFixed(2)}}</td><td>${{esc(r.started_at)}}</td></tr>`).join("") +
        `</tbody></table>`;
    }}

    // Data Dictionary
    function renderDictionary() {{
      const q = document.getElementById("dict-search").value.trim().toLowerCase();
      const layer = document.getElementById("layer-filter").value;
      const list = document.getElementById("dict-list");
      const filtered = DATA.tables.filter(t => {{
        if (layer !== "ALL" && t.layer !== layer) return false;
        if (!q) return true;
        return t.name.toLowerCase().includes(q) || t.description.toLowerCase().includes(q) ||
          t.columns.some(c => c.name.toLowerCase().includes(q));
      }});
      if (!filtered.length) {{
        list.innerHTML = '<div class="card"><p class="muted">No matching tables or columns.</p></div>';
        return;
      }}
      list.innerHTML = filtered.map(t => `
        <div class="card">
          <div class="card-head">
            <div>
              <span class="badge ${{layerClass(t.layer)}}">${{esc(t.layer)}}</span>
              <strong><code>${{esc(t.name)}}</code></strong>
              <span class="muted">(${{esc(t.type)}})</span>
            </div>
            <div class="muted">${{t.row_count.toLocaleString()}} rows · ${{t.columns.length}} columns</div>
          </div>
          ${{t.description ? `<p class="muted" style="margin:6px 0 0 0;">${{esc(t.description)}}</p>` : ""}}
          <table>
            <thead><tr><th>Column</th><th>DuckDB Type</th><th>Nullable</th><th>dbt Tests</th></tr></thead>
            <tbody>
              ${{t.columns.map(c => `
                <tr>
                  <td><code>${{esc(c.name)}}</code></td>
                  <td>${{esc(c.dtype)}}</td>
                  <td>${{esc(c.nullable)}}</td>
                  <td>${{(c.tests || []).map(ts => `<span class="badge b-test">${{esc(ts)}}</span>`).join("") || '<span class="muted">—</span>'}}</td>
                </tr>
              `).join("")}}
            </tbody>
          </table>
        </div>
      `).join("");
    }}
    document.getElementById("dict-search").addEventListener("input", renderDictionary);
    document.getElementById("layer-filter").addEventListener("change", renderDictionary);
    renderDictionary();

    // Relations
    document.getElementById("relations-table").innerHTML = `
      <table>
        <thead><tr><th>From Table</th><th>To Table</th><th>Join / Lineage Key</th><th>Cardinality</th><th>Description</th></tr></thead>
        <tbody>
          ${{DATA.relations.map(r => `
            <tr>
              <td><code>${{esc(r.from)}}</code></td>
              <td><code>${{esc(r.to)}}</code></td>
              <td><code>${{esc(r.join_key)}}</code></td>
              <td><span class="badge b-stg">${{esc(r.cardinality)}}</span></td>
              <td>${{esc(r.description)}}</td>
            </tr>
          `).join("")}}
        </tbody>
      </table>
    `;

    // Model Cards & Global SHAP
    document.getElementById("models-table").innerHTML = `
      <table>
        <thead><tr><th>Model ID</th><th>Use Case</th><th>Source Mart</th><th>Target</th><th>Rows</th><th>Pos Rate</th><th>Test ROC-AUC / C</th><th>Test PR-AUC</th><th>Top Driver</th></tr></thead>
        <tbody>
          ${{DATA.model_cards.map(m => `
            <tr>
              <td><span class="badge b-ml">${{esc(m.model_id)}}</span></td>
              <td><strong>${{esc(m.use_case)}}</strong></td>
              <td><code>${{esc(m.mart_table)}}</code></td>
              <td><code>${{esc(m.target_col)}}</code></td>
              <td>${{Number(m.total_rows || 0).toLocaleString()}}</td>
              <td>${{(100 * Number(m.positive_rate || 0)).toFixed(2)}}%</td>
              <td><strong>${{Number(m.test_roc_auc || 0).toFixed(4)}}</strong></td>
              <td>${{Number(m.test_pr_auc || 0).toFixed(4)}}</td>
              <td><code>${{esc(m.top_driver)}}</code></td>
            </tr>
          `).join("")}}
        </tbody>
      </table>
    `;

    const shapEl = document.getElementById("shap-cards");
    shapEl.innerHTML = Object.entries(DATA.global_shap).map(([prefix, rows]) => {{
      const maxVal = Math.max(...rows.map(r => Number(r.mean_abs_shap || 0)), 0.0001);
      return `
        <div class="card">
          <h4>Top Global TreeSHAP Drivers — <code>${{esc(prefix)}}</code></h4>
          <table>
            <thead><tr><th>#</th><th>Feature</th><th>Mean |SHAP|</th></tr></thead>
            <tbody>
              ${{rows.map(r => `
                <tr>
                  <td>${{r.rank}}</td>
                  <td><code>${{esc(r.feature)}}</code></td>
                  <td>
                    <span class="shap-bar-wrap"><span class="shap-bar" style="width:${{Math.round(100 * r.mean_abs_shap / maxVal)}}%"></span></span>
                    ${{Number(r.mean_abs_shap).toFixed(4)}}
                  </td>
                </tr>
              `).join("")}}
            </tbody>
          </table>
        </div>
      `;
    }}).join("");

    // Knowledge Base Cards
    function renderKB() {{
      const kind = document.getElementById("kb-filter").value;
      const q = document.getElementById("kb-search").value.trim().toLowerCase();
      const filtered = DATA.kb_items.filter(item => {{
        if (kind !== "ALL" && item.type !== kind) return false;
        if (!q) return true;
        return item.id.toLowerCase().includes(q) || item.title.toLowerCase().includes(q) ||
          item.path.toLowerCase().includes(q) || (item.code_refs || []).some(r => r.toLowerCase().includes(q));
      }});
      document.getElementById("kb-cards").innerHTML = filtered.map(item => `
        <div class="card">
          <div style="margin-bottom:6px;">
            <span class="badge b-ml">${{esc(item.id)}}</span>
            <span class="badge b-stg">${{esc(item.type)}}</span>
            <span class="badge b-mart">${{esc(item.status)}}</span>
          </div>
          <strong>${{esc(item.title)}}</strong>
          <div class="muted" style="margin-top:4px;">Doc: <code>${{esc(item.path)}}</code></div>
          ${{item.related_metrics.length ? `<div class="muted">Metrics: ${{item.related_metrics.map(x => `<code>${{esc(x)}}</code>`).join(" ")}}</div>` : ""}}
          ${{item.related_predictions.length ? `<div class="muted">Predictions: ${{item.related_predictions.map(x => `<code>${{esc(x)}}</code>`).join(" ")}}</div>` : ""}}
          ${{item.related_projects.length ? `<div class="muted">Projects: ${{item.related_projects.map(x => `<code>${{esc(x)}}</code>`).join(" ")}}</div>` : ""}}
          ${{item.code_refs.length ? `<div class="muted" style="margin-top:6px;">Code refs: ${{item.code_refs.map(x => `<code>${{esc(x)}}</code>`).join(", ")}}</div>` : ""}}
        </div>
      `).join("");
    }}
    document.getElementById("kb-filter").addEventListener("change", renderKB);
    document.getElementById("kb-search").addEventListener("input", renderKB);
    renderKB();
  </script>
</body>
</html>
"""
    OUTPUT_HTML.write_text(html_doc, encoding="utf-8")
    print(
        f"[metadata-site] Generated {OUTPUT_HTML} "
        f"({total_tables} tables, {total_cols} columns, {model_count} models, {kb_count} KB docs)"
    )
    return OUTPUT_HTML


if __name__ == "__main__":
    build_static_site()
