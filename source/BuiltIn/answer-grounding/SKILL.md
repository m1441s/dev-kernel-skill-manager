---
name: answer-grounding
description: "Audit whether an AI answer is supported by supplied evidence."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Answer Grounding

Audit whether an AI answer is supported by supplied evidence.

1. Split the answer into atomic claims and assign each a relevant source passage.
2. Check dates, entities, quantities and qualifiers. Label inference separately and flag contradictions.

## Deliverable

Produce a claim ledger and rewrite unsupported assertions as explicit unknowns.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
