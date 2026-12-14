---
name: schema-migration
description: "Plan a data model change while older clients still run."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Schema Migration

Plan a data model change while older clients still run.

1. Identify readers, writers, row counts and lock limits. Start with an additive schema.
2. Design a resumable backfill with checkpoints and old/new parity queries. Delay removal until legacy traffic ceases.

## Deliverable

Deliver phase gates, abort thresholds and recovery steps for a partially completed batch.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
