---
name: concurrency-review
description: "Find correctness risks in asynchronous application code."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Concurrency Review

Find correctness risks in asynchronous application code.

1. Map mutable state to owners and list every suspension point and lock order.
2. Interleave two requests, a cancellation and a stale callback. Locate where an obsolete result can overwrite newer state.

## Deliverable

Draw the failing timeline, state the invariant and design a deterministic barrier-based regression test.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
