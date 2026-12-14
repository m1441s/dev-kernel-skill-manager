---
name: module-extraction
description: "Separate one responsibility from a tightly coupled module."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Module Extraction

Separate one responsibility from a tightly coupled module.

1. List callers and side effects. Capture current behavior through characterization tests.
2. Introduce a narrow seam, move one pure operation and keep the old entry point delegating. Check for new dependency cycles.

## Deliverable

Return an ordered patch plan with a reversible checkpoint and parity evidence per step.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
