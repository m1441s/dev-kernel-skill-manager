---
name: config-drift
description: "Compare intended and observed configuration without exposing secrets."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "System Administration"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Config Drift

Compare intended and observed configuration without exposing secrets.

1. Obtain sanitized snapshots from the same environment and version. Identify generated or volatile fields.
2. Normalize key order and units. Distinguish explicit overrides from inherited defaults and explain effective precedence.

## Deliverable

Return a minimal drift report with owners, risks and reversible reconciliation steps.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
