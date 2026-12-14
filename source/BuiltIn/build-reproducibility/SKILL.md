---
name: build-reproducibility
description: "Explain why two builds of one revision differ."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Build Reproducibility

Explain why two builds of one revision differ.

1. Record toolchain versions, target, lockfile digest and relevant nonsecret settings.
2. Compare file inventories before bytes. Isolate timestamps, signing, absolute paths and nondeterministic ordering one variable at a time.

## Deliverable

Report the first divergent build step and a clean-room comparison that would prove the fix.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
