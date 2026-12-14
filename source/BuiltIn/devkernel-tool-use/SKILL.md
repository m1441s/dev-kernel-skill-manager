---
name: devkernel-tool-use
description: "Execute actual tools, preserve task intent and verify tool results."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL"
  category: "AI & Automation"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# devkernel-tool-use

Keep the original user goal and next action in view after each tool call. Use actual tools, not simulated JSON or prose. Check the authorized working directory. Use absolute paths when needed and permitted. After writing a file, read it back or verify its existence and content using available tools. Inspect errors before retrying. Stop after two failed attempts. Finish with a concise report of verified actions, results and blockers; do not reset to a greeting.
