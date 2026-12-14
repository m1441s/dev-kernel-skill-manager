---
name: retrieval-audit
description: "Diagnose missing evidence in document answers."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Retrieval Audit

Diagnose missing evidence in document answers.

1. Pair each question with the passage needed to answer it. Check whether that passage survived ingestion.
2. Inspect top results for coverage, irrelevant neighbors and stale versions. Separate retrieval misses from ignored evidence.

## Deliverable

Report recall at a chosen cutoff and one isolated change to test per failure class.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
