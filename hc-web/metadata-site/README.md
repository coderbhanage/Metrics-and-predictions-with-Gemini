# Static Metadata, Data Dictionary & Lineage Website

Generates a self-contained static website (`index.html`) showing:
1. End-to-end Mermaid table lineage (`raw_* → stg_* → sv_* → *_inference_results / *_inference_shap`)
2. Live searchable Data Dictionary (all DuckDB tables/views, columns, types, row counts, and `dbt` tests)
3. Explicit Table-to-Table Relations & Join Keys
4. Live Model Cards & Top Global TreeSHAP Drivers
5. Cross-linked Knowledge Base Explorer (`PROJ-`, `MET-`, `MOD-`, `PAT-`, `IDEA-`)

## Rebuild & Open Locally (macOS)
```bash
.venv/bin/python hc-web/metadata-site/build_site.py
open hc-web/metadata-site/index.html
```
