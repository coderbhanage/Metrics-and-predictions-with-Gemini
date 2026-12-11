# Use Case: Clinical NLP Named Entity Recognition (Diseases & Treatments)

> **Disclaimer:** Educational medical text NER dataset. **Not for clinical use.**

## Source
- Kaggle reference notebook: `marusagar/identifying-entities-in-healthcare-data-f1-93`

## Purpose
Extracts **Disease** and **Treatment** entity spans from unstructured clinical sentences using a CPU-friendly **Conditional Random Field (CRF)** tagger (BIO scheme). Per Conflict `C6`, explainability uses highlighted entity spans and top CRF feature weights rather than TreeSHAP (scheduled for M5).
