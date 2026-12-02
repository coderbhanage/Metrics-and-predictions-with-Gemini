# Build Plan & Milestone Gates

> **Target:** 14-day, zero-budget local MVP on macOS (`[ESTIMATE, ranges not promises]`).  
> **Rule:** Never start the next milestone until the current milestone's `"Done when"` check passes and is committed via PR.

---

## Milestone Roadmap

| Milestone | Days | Focus | Gate ("Done when") | Status |
|---|---|---|---|---|
| **M0** | 1–2 | Repo structure, `.gitignore`, NSCLC migration, `gh` CLI, governance docs | Clean two-zone layout committed & PR opened; `gh` installed; Python verified | **In Progress** |
| **M1** | 2–4 | **NSCLC End-to-End Slice** (`load_nsclc.py` → `dbt` mart → `nsclc_survival` ML pipeline → `hc-orchestrator` → Showcase & Ops web apps) | Clicking "Run `nsclc_survival`" in Ops logs a green run in `ops_pipeline_runs`, and Showcase renders interactive KM, Cox, and AFT Plotly charts from DuckDB | Pending |
| **M2** | 5–6 | **PLOS Data Layer** (download UCI Diabetes ~101k rows, EDA `.ipynb` with answers, `load_inpatient.py`, `sv_inpatient_admissions` dbt mart + tests) | Raw count = staging count; `dbt build` tests pass; class balance & leakage exclusions documented | Pending |
| **M3** | 7–8 | **PLOS ML + TreeSHAP** (`hc-ml/pipelines/inpatient_plos/train.py` & `score.py`) | Honest test AUC logged; `plos_inference_results` (1 row/encounter) & `plos_inference_shap` (top 5 drivers) verified in DuckDB | Pending |
| **M4** | 9–11 | **PLOS Showcase + Guardrailed Gemini Chat** (KPI drill-down, TreeSHAP chart, allow-listed `tools.py` + `< 10` suppression + Gemini/template fallback) | All 3 PLOS views work in Showcase; `inpatient_plos` runs end-to-end from Ops console; LLM guardrails verified | Pending |
| **M5** | 12 | **Hardening & Tests** (automated guardrail tests, empty/loading/error states, DB lock checks) | `pytest` suite passes cleanly; fallback mode works without API key | Pending |
| **M6** | 13–14 | **Final Docs, Demo Script & Optional Deploy** | End-to-end demo script runs cleanly from scratch; READMEs updated | Pending |

---

## M0 Checklist (Current Milestone)

- [x] `M0-S1`: Install GitHub CLI (`gh 2.106.0`) and check Python (`pyenv` 3.13.1 + CLT 3.9.6 found).
- [x] `M0-S2`: Merge initial project files PR into `main` (`9e75a78`).
- [x] `M0-S3`: Create `feature/m0-repo-structure`, scaffold `use-cases/`, `hc-data/`, `hc-ml/`, `hc-orchestrator/`, `hc-web/`, `warehouse/`, `docs/`.
- [x] `M0-S4`: Move NSCLC CSV, notebook (with updated `DATA_FILE` path), and report PDF into `use-cases/nsclc-survival/`.
- [x] `M0-S5`: Add root `.gitignore`, layer READMEs, `docs/ASSUMPTIONS_AND_DECISIONS.md`, and `docs/BUILD_PLAN.md`.
- [ ] `M0-S6`: Authenticate `gh` (`gh auth login` — one-time user browser login) and open/merge the M0 PR.

*(Detailed step-by-step commands for **M1** will be expanded and executed once **M0** is verified and approved.)*
