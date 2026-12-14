---
name: capacity-plan
description: "Estimate when a service will exhaust a resource."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "System Administration"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Capacity Plan

Estimate when a service will exhaust a resource.

1. Collect historical peaks, growth rates, quotas and provisioning lead times.
2. Model normal growth and a demand spike. Check CPU, memory, storage and throughput independently.

## Deliverable

Return the first projected constraint, uncertainty range and trigger for ordering additional capacity.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
