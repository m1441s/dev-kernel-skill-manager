---
name: workflow-retry
description: "Prevent duplicate side effects in retried automations."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Workflow Retry

Prevent duplicate side effects in retried automations.

1. Mark each step as read, reversible write or irreversible action. Define a stable operation identifier.
2. Simulate a timeout after a successful write. Check authoritative state before retrying and cap attempts with backoff.

## Deliverable

Deliver a retry matrix and a manual reconciliation procedure for ambiguous outcomes.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
