---
name: dataset-profile
description: "Assess a table before analysis."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Data & Analytics"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Dataset Profile

Assess a table before analysis.

1. Define row grain, expected keys, units and date coverage. Record raw row count before transformations.
2. Measure missingness, uniqueness, ranges and invalid formats by column. Inspect outliers using masked examples.

## Deliverable

Return a quality report with blocking issues and reversible cleaning rules.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
