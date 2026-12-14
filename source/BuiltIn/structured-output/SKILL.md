---
name: structured-output
description: "Design a reliable machine-readable assistant response."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Structured Output

Design a reliable machine-readable assistant response.

1. List required keys, allowed types and how missing evidence should be represented.
2. Define a strict schema and fixtures for empty arrays, extra keys and invalid enums. Refuse silently guessed values.

## Deliverable

Return a valid example, invalid counterexample and bounded retry or review policy.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
