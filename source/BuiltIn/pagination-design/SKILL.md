---
name: pagination-design
description: "Design stable pagination over changing records."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Pagination Design

Design stable pagination over changing records.

1. Define ordering, tie breaker and snapshot guarantees. Identify which fields may change between pages.
2. Walk through insertion, deletion and equal sort keys at a page boundary. Bind opaque cursors to filters and sort order.

## Deliverable

Give first, next and expired cursor examples plus a test for missing or repeated IDs.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
