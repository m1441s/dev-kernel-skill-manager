---
name: context-budget
description: "Fit essential evidence into an assistant context limit."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Context Budget

Fit essential evidence into an assistant context limit.

1. Reserve space for output and instructions. Estimate cost by source and rank passages by decision relevance.
2. Remove repeated material, retain caveats and preserve citations for compressed claims. Keep untrusted excerpts clearly delimited.

## Deliverable

Return an ordered context pack and a list of omissions that could change the answer.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
