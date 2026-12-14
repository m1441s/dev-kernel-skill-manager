---
name: automation-dry-run
description: "Preview a batch automation before any writes."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Automation Dry Run

Preview a batch automation before any writes.

1. Freeze the input list and identify each target with a stable key. Compute proposed differences in memory.
2. Flag collisions, no-ops, missing targets and out-of-scope changes. Recheck source versions before execution.

## Deliverable

Return add, change, skip and blocked counts with sample diffs and an approval checkpoint.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
