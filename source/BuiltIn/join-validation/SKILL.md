---
name: join-validation
description: "Prevent silent duplication when combining tables."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Data & Analytics"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Join Validation

Prevent silent duplication when combining tables.

1. Declare expected relationship and profile key multiplicities on both sides including nulls.
2. Estimate output rows from per-key counts. Compare unmatched keys and totals before and after joining.

## Deliverable

Provide a reconciliation table and assertions that stop unexpected many-to-many expansion.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
