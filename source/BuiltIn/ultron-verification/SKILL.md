---
name: ultron-verification
description: "Use before reporting completion, a successful fix, build or test result."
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

# Verification

Evidence before claims.
1. Match each acceptance criterion to a concrete check.
2. For saved files, list the authorized parent directory and read back the exact path and relevant content.
3. Run fresh authorized tests/build/browser checks. Read actual output, exit status and failure counts where available.
4. Inspect changed files for unintended edits. Check original bug and regressions. For web UI check navigation, keyboard, contrast and mobile layout when tools allow.
5. Report exact paths, actual commands/checks, results and limitations. Distinguish source inspection from runtime tests and artifacts from workspace files.
If evidence is missing or contradictory, investigate or report incomplete. Never claim deployment readiness from file creation alone.

Follow AGENTS.md and user permissions. Load other skills only when relevant and available.
