# Maintaining Askdodo Skills

This repository distributes independent instructions, documented examples, read-only helpers and client packaging. It is not an SDK or an Askdodo service. Do not invent endpoints, models, prices, OAuth scopes, tool names or platform relationships.

- Read the relevant `SKILL.md` and linked references before editing it. Keep frontmatter `name` equal to the directory name, with a concise task-specific `description`. Preserve complete standalone folders and graceful public-documentation/REST fallbacks.
- Use official Askdodo contracts and the live public catalog for product facts. State lookup dates and billing assumptions; a catalog check does not prove paid generation works. Preserve accepted task IDs before retrying an uncertain submission.
- Keep secrets, private inputs, generated media and temporary diagnostics out of Git. Do not execute copied upstream reference code. Do not run authenticated inference, change account settings or publish without task authorization.
- After changing skills, run `python3 scripts/repository.py generate` and `python3 scripts/repository.py check`. Compile Python into a temporary cache if needed. Run relevant helpers with `--help` or documented public read-only inputs. Online checks are optional locally and separate from offline PR integrity.
- Do not install clients or modify personal client configuration to validate packaging. Use isolated temporary configuration and project directories. Record file installation, schema validation, client loading and paid execution separately.
- Update `VERSION`, all plugin manifests, the generated index and `CHANGELOG.md` together when preparing a version. A version in source is not evidence of a published release. Publishing, tags and remote pushes follow the user's authorization.

The contribution template lives in `templates/skill.md.template`; it must never become an extra discoverable `SKILL.md`.
