---
name: supply-chain-review
description: "Review software release provenance before adoption."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Cybersecurity"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Supply Chain Review

Review software release provenance before adoption.

1. Gather package origin, pinned version, publisher and available build attestations from provided records.
2. Compare artifact digests with trusted release records. Flag unexplained source changes and missing maintenance evidence.

## Deliverable

Return an adoption checklist with unresolved evidence and a quarantine recommendation for mismatches.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
