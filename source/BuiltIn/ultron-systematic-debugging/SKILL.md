---
name: ultron-systematic-debugging
description: "Use when a bug, test failure or unexpected behavior occurs."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "Jesse Vincent (Superpowers) · adapted by DEV KERNEL"
  original_author: "Jesse Vincent"
  adapted_by: "DEV KERNEL"
  source: "https://github.com/obra/superpowers"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Systematic Debugging

Do not patch before investigating the root cause.
1. Read the exact error and relevant source. Reproduce the failure with a minimal case; record expected versus actual behavior.
2. Inspect recent changes and trace inputs, state and outputs across affected boundaries. Compare with a working case.
3. State one evidence-based hypothesis and test it. If disproved, revise it rather than stacking speculative patches.
4. Use ultron-test-driven-development for a regression test where tools permit. Make the smallest root-cause fix.
5. Re-run the original failing case and related passing cases. If still failing, inspect new evidence; after two unsuccessful repair attempts report the blocker and ask before further changes.
Never hide errors, weaken tests or delete existing code to force success.

Follow AGENTS.md and user permissions. Load other skills only when relevant and available.
