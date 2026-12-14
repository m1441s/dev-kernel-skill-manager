---
name: ultron-code-review
description: "Use after meaningful changes or when receiving review feedback."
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

# Code Review

Review the requirements and actual changed code, not the implementation summary. Check correctness, edge cases, regressions, security, accessibility and maintainability.
Use a separate reviewer only if supported and authorized; otherwise perform a focused self-review and label it as such. Do not pretend another agent ran.
Report findings with severity, file/location, evidence and suggested fix. Prioritize critical and important issues; defer minor issues explicitly.
Validate incoming feedback against the actual code and requirements before changing anything. Ask about unclear or conflicting feedback.
Fix confirmed issues within scope and run fresh regression checks using ultron-verification. Do not commit, push or deploy without authorization.

Follow AGENTS.md and user permissions. Load other skills only when relevant and available.
