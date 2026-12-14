---
name: error-design
description: "Make application failures actionable for users and operators."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Error Design

Make application failures actionable for users and operators.

1. Inventory failures by boundary. Separate invalid input, unavailable services and internal defects.
2. Map each to a stable code, safe message, retry policy and redacted diagnostic context. Preserve unsaved input.

## Deliverable

Provide example error responses and verify a user can recover without reading internal logs.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
