---
name: log-redaction
description: "Design a privacy-preserving application logging policy."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Cybersecurity"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Log Redaction

Design a privacy-preserving application logging policy.

1. Use synthetic events to inventory fields and nested values. Classify each by operational need and sensitivity.
2. Prefer an allowlist, suppress raw payloads and bound retention. Check failures and exception paths for accidental disclosure.

## Deliverable

Produce sanitized examples and tests ensuring sensitive placeholders never reach output.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
