# Metrics & Predictions Platform (with Gemini)

A modular, zero-budget healthcare analytics, survival/ML prediction, and operations platform built on **DuckDB + `dbt-core` + Python + Streamlit/Plotly + Gemini**, designed to grow cleanly as new business use cases are added.

> **Status:** M3 complete (6 active use cases, 4 LightGBM + TreeSHAP pipelines + NSCLC survival live in DuckDB, cross-linked Knowledge Base under `docs/00-index/`, and static Metadata & Lineage website at `hc-web/metadata-site/index.html`). Next: M4 (Showcase pages for tabular SHAP + guardrailed Gemini chat).  
> **Not for clinical use.** All datasets are public, de-identified, or experimental synthetic.

---

## 1. Two-Zone Architecture

This repository cleanly separates **business use-case research** (data, `.ipynb` notebooks with saved answers, reports) from **isolated engineering layers** that communicate only through a shared local DuckDB warehouse (`warehouse/hc.duckdb`).

```mermaid
flowchart LR
    subgraph Z1["Zone 1: use-cases/ (Research & Notebooks)"]
        UC1["nsclc-survival/<br/>data + .ipynb + report"]
        UC2["inpatient-plos/<br/>data/raw + .ipynb + report"]
    end

    subgraph Z2["Zone 2: Production Engineering Layers"]
        DATA["hc-data/<br/>loaders + dbt-core marts"]
        ML["hc-ml/<br/>survival + ML + TreeSHAP"]
        ORCH["hc-orchestrator/<br/>lightweight runner + run logs"]
        DB[("warehouse/hc.duckdb<br/>(git-ignored)")]
        SHOW["hc-web/showcase (Port 8501)<br/>Interactive Graphs + Guardrailed Chat"]
        OPS["hc-web/ops (Port 8502)<br/>Job Monitor & Orchestration Console"]
        LLM["Gemini API<br/>(allow-listed tool results only)"]
    end

    UC1 --> DATA
    UC2 --> DATA
    DATA -->|"writes raw/stg/sv_*"| DB
    DB -->|"reads sv_*"| ML
    ML -->|"writes predictions & SHAP"| DB
    ORCH -->|"triggers & logs ops_pipeline_runs"| DB
    DB -->|"short-lived read-only"| SHOW
    DB -->|"short-lived read-only"| OPS
    OPS -->|"triggers"| ORCH
    SHOW <-->|"aggregated/de-identified only"| LLM
```

---

## 2. Repository Layout

| Folder | Purpose |
|---|---|
| [`use-cases/`](use-cases/README.md) | Self-contained business use cases (`nsclc-survival/`, `inpatient-plos/`, and future use cases) with data, `.ipynb` notebooks preserving answers, and reports |
| [`hc-data/`](hc-data/README.md) | Raw CSV loaders + `dbt-core` (`dbt-duckdb`) staging & governed semantic marts + data tests |
| [`hc-ml/`](hc-ml/README.md) | Reproducible preprocessing, survival/ML training, and batch scoring + TreeSHAP |
| [`hc-orchestrator/`](hc-orchestrator/README.md) | Lightweight Python pipeline runner logging run status, timing, row counts & errors to DuckDB |
| [`hc-web/`](hc-web/README.md) | Two Streamlit + Plotly web apps: **Showcase** (per-use-case graphs & chat) and **Ops** (job monitor & trigger console) |
| `warehouse/` | Local DuckDB database file (`hc.duckdb`, git-ignored) |
| [`docs/`](docs/) | Planning transcript, [`ASSUMPTIONS_AND_DECISIONS.md`](docs/ASSUMPTIONS_AND_DECISIONS.md), and [`BUILD_PLAN.md`](docs/BUILD_PLAN.md) |

---

## 3. Active Business Use Cases

1. **NSCLC Lung Cancer Survival Analysis** ([`use-cases/nsclc-survival/`](use-cases/nsclc-survival/README.md)) — TCIA NSCLC-Radiomics (422 patients): Kaplan-Meier curves, log-rank tests, Cox proportional hazards, and parametric AFT survival quantiles. *(Productionized first in M1.)*
2. **Inpatient Prolonged Length of Stay (PLOS)** ([`use-cases/inpatient-plos/`](use-cases/inpatient-plos/README.md)) — UCI Diabetes 130-US Hospitals (~101k stays): at-admission PLOS (`>= 7` days) tree model, TreeSHAP explanations, KPI drill-down, and guardrailed Gemini chat. *(Productionized in M2–M4.)*

---

## 4. Core Guardrails & Technology Choices

- **Warehouse & Transform:** DuckDB + `dbt-core` (`dbt-duckdb`) — free, local, governed SQL with automated tests (`D2`).
- **Websites:** Two Streamlit + Plotly apps (`hc-web/showcase` & `hc-web/ops`) with short-lived read-only DuckDB connections (`D6`).
- **Orchestration:** Lightweight Python runner + DuckDB `ops_pipeline_runs` metadata table (`D6`).
- **LLM Safety:** Gemini never writes SQL, never connects to DuckDB, and never sees patient IDs. Small groups (`< 10`) are suppressed; deterministic template fallback works with zero API key.
- **Zero Leakage:** Train-only imputation (NSCLC) and strict at-admission feature filtering (PLOS).

See [`docs/ASSUMPTIONS_AND_DECISIONS.md`](docs/ASSUMPTIONS_AND_DECISIONS.md) and [`docs/BUILD_PLAN.md`](docs/BUILD_PLAN.md) for the full Decision Log, Assumption Register, and milestone gates.

---

## 5. Quickstart (macOS)

```bash
# 1. Create virtual environment and install all layer requirements
python3 -m venv .venv
source .venv/bin/activate
pip install -r hc-data/requirements.txt -r hc-ml/requirements.txt -r hc-orchestrator/requirements.txt -r hc-web/requirements.txt

# 2. Run the NSCLC end-to-end pipeline via the lightweight orchestrator
python hc-orchestrator/runner.py --use-case nsclc_survival

# 3. Launch Website 1 — Analytics & Graphs Showcase (http://localhost:8501)
streamlit run hc-web/showcase/app.py --server.port 8501

# 4. In a second terminal, launch Website 2 — Job Monitor & Orchestrator (http://localhost:8502)
streamlit run hc-web/ops/app.py --server.port 8502
```
