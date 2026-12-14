---
name: dependency-upgrade
description: "Evaluate a library update with minimal regression risk."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Dependency Upgrade

Evaluate a library update with minimal regression risk.

1. Compare locked and proposed dependency trees, supported runtimes and migration notes supplied by the project.
2. Identify changed transitive packages and exercise representative public calls in isolation. Avoid unrelated lockfile churn.

## Deliverable

Provide a compatibility table, smallest upgrade sequence and rollback to the prior lock.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
