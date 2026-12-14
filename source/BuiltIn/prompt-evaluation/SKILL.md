---
name: prompt-evaluation
description: "Compare prompt revisions on a fixed task set."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Prompt Evaluation

Compare prompt revisions on a fixed task set.

1. Collect representative, ambiguous and unanswerable examples with expected outcomes. Reserve unseen cases.
2. Blind the variant labels, hold model settings fixed and grade factuality separately from style across repeated runs.

## Deliverable

Return paired wins, regressions and uncertain cases with raw denominators and a release rule.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
