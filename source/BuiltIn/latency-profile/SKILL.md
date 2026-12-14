---
name: latency-profile
description: "Diagnose a slow user journey from measured timings."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Latency Profile

Diagnose a slow user journey from measured timings.

1. Fix dataset, device and warmup. Separate cold starts from repeat operations.
2. Compare median and tail latency across runs. Trace the longest request and isolate waiting from CPU time without summing parallel spans.

## Deliverable

Rank bottlenecks by measured contribution and propose a controlled before/after benchmark.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
