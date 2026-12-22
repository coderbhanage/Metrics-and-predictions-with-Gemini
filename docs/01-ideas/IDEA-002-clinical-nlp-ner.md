---
id: IDEA-002
type: idea
status: seed
related_metrics: []
related_predictions: []
related_projects: [PROJ-003]
code_refs:
  - use-cases/clinical-nlp-ner/README.md
---

# IDEA-002: Clinical NLP Named Entity Recognition (Diseases & Treatments)

## Hypothesis
Using a CPU-friendly Conditional Random Field (CRF) modeled on Kaggle `marusagar/identifying-entities-in-healthcare-data-f1-93`, extract **Disease** and **Treatment** spans from medical text without GPU cost.

## Explainability Note (Conflict C6)
TreeSHAP does not apply to sequence taggers; explainability uses highlighted BIO spans and top CRF transition/state weights.
