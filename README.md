# Project

This repository holds two things:

1. **Healthcare Metrics & Predictions Platform** (this README): a 14-day, zero-budget MVP that lets a user chat in plain English with governed healthcare data and see ML predictions with SHAP explanations.
2. **NSCLC survival analysis** (existing files in the repo root: `EDA.Rmd`, `app.R`, `NSCLC_Survival_Analysis.ipynb`, the CSV, the PDF and the Word document). These are untouched by the platform work.

> **Status:** M0/M1 skeleton scaffolded. Not yet run end-to-end on a laptop. Row counts and commands below are expectations to verify, not results.
> **Not for clinical use.** The MVP uses a public, de-identified dataset and makes no claim of clinical validity.

---

## 1. What is this product?

Plain-language version: hospitals hold a lot of data, but a manager or clinician cannot easily ask "what share of patients stay longer than a week, and why?". This platform lets them type that question, shows the answer as a table, lets them drill down (age group, then admission type, then individual encounters), and shows for each encounter why the model flagged it, using SHAP (a method that shows which inputs pushed a prediction up or down).

**MVP use case:** Prolonged Length of Stay (PLOS), defined as 7 or more days in hospital `[ASSUMPTION A8, class balance to be checked in M2]`.

### Users

| Role | Wants |
|---|---|
| Analyst / unit leader | A KPI such as the prolonged-stay rate, then drill-down into what drives it |
| Clinician | The risk score of one encounter and the top reasons behind it |
| Data engineer | One governed definition of every metric |
| ML engineer | Predictions computed ahead of time and stored |

---

## 2. System design

### 2.1 Big picture

```mermaid
flowchart LR
    U["User (analyst / clinician)"] --> UI["Streamlit UI<br/>hc-chat"]
    UI --> TF["Approved tool functions<br/>get_kpi, drill_down, get_explanation"]
    TF --> DB[("DuckDB file<br/>warehouse/hc.duckdb")]
    TF -->|"aggregated results only"| LLM["Gemini API"]
    LLM -->|"plain-English text"| UI

    subgraph R1["Repo area 1: hc-data"]
        CSV["UCI CSV<br/>raw/diabetic_data.csv"] --> LOAD["load_raw.py"]
        LOAD --> RAW["raw_encounters"]
        RAW --> STG["stg_encounters (dbt)"]
        STG --> SV["sv_inpatient_admissions (dbt)"]
    end

    subgraph R2["Repo area 2: hc-ml"]
        TRAIN["train.py"] --> SCORE["score.py + TreeSHAP"]
    end

    RAW --> DB
    STG --> DB
    SV --> DB
    SV --> TRAIN
    SCORE --> IR["inference_results<br/>inference_shap"]
    IR --> DB
```

Analogy: DuckDB is a spreadsheet that understands SQL. dbt is the recipe book that cooks raw data into clean tables. The tool functions are a waiter who only serves items on the menu; the LLM cannot walk into the kitchen.

### 2.2 How the original design was adapted

The source documents describe Snowflake, dbt Cloud, Spark/Ray, MCP servers and Cloud Run. With a zero budget, a two-week deadline and a beginner engineer, the MVP uses the same architecture with free, local equivalents.

| Original requirement | MVP choice | Why |
|---|---|---|
| Snowflake + dbt Cloud | DuckDB + dbt-core (`dbt-duckdb`) | Free, one file, same SQL concepts. Snowflake has a trial, not a free tier `[verify on Snowflake pricing]` |
| Spark / Ray / GPU | One Python script | About 100k rows do not need a cluster |
| Billion-row Kaggle data | UCI "Diabetes 130-US hospitals" (about 100k stays) | Free, public, de-identified `[verify file at archive.ics.uci.edu]` |
| Epic data | Public data now, swap later | More data to be supplied |
| MCP servers | Plain Python tool functions (MCP is a stretch goal) | Same safety idea: the LLM only calls approved functions |
| Cloud Run | Run locally, deploy only if time allows | Deployment is where beginners lose days |
| Four use cases | PLOS only | Dataset supports it directly |

### 2.3 Repository layout (the "three repos" rule)

The source design asks for strict separation of data, ML and chat. This repo keeps that separation as three top-level folders that hand data to each other only through one shared database file.

```mermaid
flowchart TB
    ROOT["Project (this repo)"] --> D["hc-data/<br/>load + dbt models"]
    ROOT --> M["hc-ml/<br/>train + batch score + SHAP"]
    ROOT --> C["hc-chat/<br/>Streamlit app + tool functions"]
    ROOT --> W["warehouse/<br/>hc.duckdb (git-ignored)"]
    ROOT --> DOC["docs/<br/>prompt, summary, decisions, plan"]
    ROOT --> OLD["Existing NSCLC survival files<br/>(unchanged)"]
    D -->|writes| W
    M -->|reads / writes| W
    C -->|"reads (read_only)"| W
```

If you later want true separate GitHub repos, each folder can be split out; they share no code.

### 2.4 Chat request flow and guardrails

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant LLM as Gemini API
    participant TF as Tool functions
    participant DB as DuckDB (read-only)

    User->>UI: "What is the prolonged stay rate by age group?"
    UI->>LLM: question + list of allowed tools
    LLM->>TF: get_kpi(metric, group_by)
    TF->>TF: check metric and column are on the allow-list
    TF->>DB: parameterized SQL
    DB-->>TF: rows
    TF->>TF: suppress groups under 10 patients (proposal)
    TF-->>LLM: aggregated table
    LLM-->>UI: one-paragraph summary
    UI-->>User: table + summary + "Not for clinical use" banner
```

Guardrails:

- The LLM never writes or runs SQL; it can only call the three approved functions.
- Metrics and columns come from allow-lists; SQL is parameterized.
- The app opens the database read-only.
- Groups smaller than 10 are suppressed (10 is a proposal that needs approval).
- Patient-level SHAP values are rendered directly by the UI; the LLM sees only feature names and values, never IDs.
- Secrets live in a git-ignored `.env`. If the Gemini free tier is unavailable or its terms are unsuitable, the app falls back to template text with no LLM `[verify current free-tier limits and data-use terms]`.

### 2.5 Data model

```mermaid
erDiagram
    RAW_ENCOUNTERS ||--|| STG_ENCOUNTERS : "cleaned into"
    STG_ENCOUNTERS ||--|| SV_INPATIENT_ADMISSIONS : "governed as"
    SV_INPATIENT_ADMISSIONS ||--o| INFERENCE_RESULTS : "scored as"
    INFERENCE_RESULTS ||--o{ INFERENCE_SHAP : "explained by"

    RAW_ENCOUNTERS {
        string all_csv_columns "loaded unchanged, ? is missing"
    }
    STG_ENCOUNTERS {
        int encounter_id
        string age
        int time_in_hospital
    }
    SV_INPATIENT_ADMISSIONS {
        int encounter_id
        string age_band
        string admission_type
        string admission_source
        string primary_dx_group
        int prior_inpatient
        int prior_emergency
        int prior_outpatient
        int time_in_hospital
        boolean is_prolonged_los
        boolean readmitted_30d
    }
    INFERENCE_RESULTS {
        int encounter_id
        string model_version
        timestamp scored_at
        float prob_prolonged
    }
    INFERENCE_SHAP {
        int encounter_id
        string feature
        float shap_value
        int rank
    }
```

`[PROPOSAL]` Column names for the mart are verified against the real file in M2. In M1 only `encounter_id`, `age` and `time_in_hospital` are used.

**Leakage warning:** `time_in_hospital` defines the label, so it must never be a model feature. Lab and medication counts are recorded during the stay and are excluded because the model predicts at admission `[ASSUMPTION A7]`. Patient identifiers are dropped. The model will be weaker for it, and that is the honest result.

### 2.6 Technology choices

| Layer | Choice | Alternative and why not |
|---|---|---|
| Language | Python 3.x | None needed |
| Warehouse | DuckDB | Snowflake: not free long-term. SQLite: weak for analytics |
| Transform | dbt-core + dbt-duckdb | dbt Cloud: account setup and limits. Plain SQL: no tests or lineage |
| ML | scikit-learn + XGBoost or LightGBM | Neural nets: no TreeSHAP, overkill |
| Explanation | `shap` TreeExplainer | LIME: slower, less consistent |
| UI | Streamlit | Flask/React: far more code for a beginner |
| LLM | Gemini API (Google Python SDK) | Local LLM: heavy on a laptop |
| Hosting | Local first | Cloud Run: extra concepts, stretch goal |

Version policy: use the current stable release and verify exact package names in each tool's official docs.

### 2.7 Tool functions (replaces API endpoints)

| Function | Input | Output | Guardrail |
|---|---|---|---|
| `get_kpi(metric, group_by)` | Allowed metric, one allowed column | Rate and count table | Suppress groups under 10 |
| `drill_down(metric, group_by, group_value, next_level)` | As above | Next-level table | Same |
| `get_explanation(encounter_id)` | Encounter ID | Score and top 3 SHAP drivers | UI shows numbers directly; LLM sees no IDs |

### 2.8 UI screens

1. Chat with a result table under each answer.
2. KPI drill-down.
3. Encounter explanation with a SHAP bar chart.

Every screen needs empty, loading and error states and the banner "Demo with public data. Not for clinical use."

---

## 3. Scope

**In scope (MVP):** load the public dataset into DuckDB; dbt models raw → staging → `sv_inpatient_admissions`; one tree-based PLOS model; batch scoring with TreeSHAP written to `inference_results` and `inference_shap`; Streamlit app with chat, drill-down and explanation; Gemini phrasing of approved function results; READMEs and a demo script.

**Out of scope (later list):** readmission, ASC, sepsis, NSCLC, ED surge, scheduling, Clinical NLP/BioBERT, Snowflake, Spark/Ray, GPUs, billion-row tests, MCP server, login/SSO, real PHI, any claim of clinical validity.

**Stretch, in order:** S1 deploy to a free host, S2 readmission model, S3 MCP wrapper, S4 synthetic scale test.

### User stories and acceptance criteria

| ID | Story | Given / When / Then |
|---|---|---|
| US1 | As a data engineer, I want one governed definition of the data. | Given the raw CSV is loaded, when I run `dbt build`, then `sv_inpatient_admissions` exists with row count equal to the CSV minus documented exclusions, and all dbt tests pass. |
| US2 | As an ML engineer, I want predictions stored ahead of time. | Given the mart exists, when I run `python score.py`, then `inference_results` has one row per scored encounter with a probability between 0 and 1, and `inference_shap` has the top 5 features per encounter. |
| US3 | As an analyst, I want a KPI in plain English. | Given the app is running, when I ask "What is the prolonged stay rate by age group?", then I see a table matching a manual SQL check plus a one-paragraph summary. |
| US4 | As an analyst, I want to drill from a KPI to its drivers. | Given a KPI table, when I choose a group (e.g. age 70-80), then I see the next level down, then a list of encounters with their flags. |
| US5 | As a clinician, I want to know why a case was flagged. | Given an encounter ID, when I open it, then I see the risk score, the top 3 signed SHAP drivers, and a sentence that uses only those numbers. |
| US6 | As a compliance reviewer, I want the LLM restricted. | Given any chat input, when the LLM replies, then it called only approved functions, never ran its own SQL, and groups under 10 were suppressed. |

---

## 4. Build plan (14 days, estimates not promises)

| Days | Milestone | Outcome |
|---|---|---|
| 1-2 | M0 Setup | Tools installed, repo and folders ready |
| 2-3 | M1 Skeleton | CSV → DuckDB → dbt → Streamlit shows a row count |
| 4-5 | M2 Data layer | Semantic mart with dbt tests, class-balance check |
| 6-8 | M3 ML + SHAP | Model trained, results tables written |
| 9-11 | M4 Chat | Chat, drill-down and explanation work locally |
| 12 | M5 Hardening | Guardrails, error handling, tests |
| 13-14 | M6 Docs and demo | READMEs, demo script, deploy if time |

Hard stop on new features on Day 11. Detailed steps are in [`docs/BUILD_PLAN.md`](docs/BUILD_PLAN.md); M2 to M6 will be expanded after M1 is confirmed.

### Run the M1 skeleton

Run from the repo root. Commands use bash; on Windows activate with `.venv\Scripts\activate`.

```bash
# 1. Download the dataset into hc-data/raw/ (see hc-data/README.md), then:
cd hc-data
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python load_raw.py                 # prints the raw row count
dbt run --profiles-dir .           # builds stg_encounters

# 2. Show it in the app
cd ../hc-chat
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The three counts (raw, staging, app) must match; roughly 100k rows are expected `[verify]`.

---

## 5. Risks

| Risk | Mitigation |
|---|---|
| Too much scope for 2 weeks | One use case; hard stop Day 11 |
| Environment setup eats days | Exact steps; paste exact errors when stuck |
| Gemini free limits or terms change | Cache answers; template-text fallback |
| Weak model after leakage removal | Accept it and report the metric honestly |
| Class imbalance | Check in M2; report AUC, not just accuracy |
| Beginner overwhelm | Finish milestones in order; never skip a verify step |
| Privacy | Public de-identified data only; no patient-level data to the LLM |

## 6. Documentation

- [`docs/ASSUMPTIONS_AND_DECISIONS.md`](docs/ASSUMPTIONS_AND_DECISIONS.md): decision log and assumption register
- [`docs/BUILD_PLAN.md`](docs/BUILD_PLAN.md): milestone steps
- [`docs/Recreate_Knowledge_Base_Prompt.md`](docs/Recreate_Knowledge_Base_Prompt.md): prompt that recreates this knowledge base
- [`docs/Chat_Summary_Documented.md`](docs/Chat_Summary_Documented.md): summary of the planning chat
