---
name: ultron-test-driven-development
description: "Use for new behavior, bug fixes and behavior-preserving refactors."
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

# Test Driven Development

RED: Write a small test of the required behavior using existing test tools. Run it and confirm it fails for the intended reason, not a broken test setup.
GREEN: Make the smallest implementation change that satisfies the test. Run the test and relevant existing tests.
REFACTOR: Improve structure only when needed; re-run tests after each change.
For UI, test actual event handlers, keyboard input, error recovery and responsive behavior where supported. Include edge cases.
Do not delete existing implementations, change expected results to match bugs, or install test dependencies without approval.
If execution is unavailable, report tests as not run and provide reproducible manual checks; do not simulate evidence.

Follow AGENTS.md and user permissions. Load other skills only when relevant and available.
