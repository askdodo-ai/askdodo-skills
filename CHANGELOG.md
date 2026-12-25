# Changelog

## 0.1.2 — 2026-12-25

- Preserve original UTF-8 code points and line endings in speech estimates and submission examples.
- Identify standard-library Gateway requests explicitly, including the public model discovery example.
- Reconcile balances using exact signed microUSD fields and distinguish video quote bodies from queue bodies.
- Check migration finish reasons and content; clarify reasoning allowances, temporary upstream errors and uncertain-request recovery.
- Document limited temporary OAuth/model-discovery acceptance and the observed strict base64 voice-preview handling without claiming universal end-to-end coverage.
- Keep the earlier version 0.1.0 installation checks clearly separate from later API acceptance.
- Supply Claude's listing icon as a 512-pixel PNG rendering of the existing original SVG.

## 0.1.1 — 2026-12-25

- Keep all 34 discovery descriptions complete within short client previews.
- Make async audio identifiers, polling states and expiry handling explicit; spell out per-1K-character speech billing and per-segment rounding.
- Clarify executable chat examples and avoid unnecessary paid tool continuations.
- Explain how to locate project and plugin skill paths before reinstalling.

## 0.1.0 — 2026-12-25

- Expand API references, model routing, budgeting and deliverable workflows while keeping every skill independently installable.
- Add GitHub-first installation, client plugin manifests, repository marketplaces, an original package icon and an optional OAuth MCP guide.
- Add a generated skill inventory, offline metadata/link/package integrity, and scheduled read-only public catalog/documentation drift reports.
- Add contribution and security guidance, templates, version coordination and MIT licensing.

The original 13 skills remain available under their existing names. Plugin installation adds a client namespace (for example `/askdodo:askdodo-video-cost` in Claude Code); direct Skills CLI installation retains the original skill invocation.
