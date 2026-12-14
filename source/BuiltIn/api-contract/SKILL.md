---
name: api-contract
description: "Specify an endpoint before client and server work diverge."
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
  author: "DEV KERNEL (AI-assisted catalog)"
  category: "Software Engineering"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

# Api Contract

Specify an endpoint before client and server work diverge.

1. Trace one request from caller to response. Define required fields, nullability, units and stable error codes.
2. Write success and malformed examples plus a retry after timeout. Identify the idempotency key and its lifetime.

## Deliverable

Return a contract table and a consumer test that fails on a breaking field change.

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.
