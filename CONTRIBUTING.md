# Contributing

Propose a focused change that improves a real Askdodo task. Read [AGENTS.md](AGENTS.md), [the skill guide](docs/skills.md) and the closest existing skill first. Keep each skill independently installable. Link relevant companion skills as optional navigation and include a fallback when they are unavailable.

Copy [the authoring template](templates/skill.md.template) into `skills/askdodo-your-task/SKILL.md`, replace its fields, and add only resources the task actually needs. Put long contracts and examples in `references/`. Describe when the skill applies, required inputs, current official sources, authorization boundaries, result verification and recovery from uncertain submissions. Include Python and TypeScript examples only when supported by the real contract. Never put credentials, private material, invented responses or paid test results into examples.

The repository maintenance scripts require **Python 3.11+** (`repository.py` uses the standard-library `tomllib` parser). Run these from the repository root:

```sh
python3 scripts/repository.py generate
python3 scripts/repository.py check
PYTHONPYCACHEPREFIX="$TMPDIR/askdodo-pycache" python3 -m compileall -q scripts skills
claude plugin validate . --strict
```

Explain validation results and limitations in your PR. No API key is needed for offline checks. For online review, run `python3 scripts/catalog_watch.py --output "$TMPDIR/askdodo-public-models.json"` and `python3 scripts/check_web_links.py`; these only read public HTTPS resources. The link checker uses an explicit host allowlist and checks Markdown links outside fenced examples. It does not validate every URL in code.

The scheduled watch reports drift and uploads a public snapshot; it never edits instructions, opens PRs, submits generation or updates prices automatically. Review changed IDs, configurations, billing units, capability and privacy fields against the source. Update the baseline deliberately with `python3 scripts/catalog_watch.py --output catalog/public-models.json` only after reviewing the temporary report and affected examples, then rerun it to check the refreshed baseline. Keep source provenance and retrieval time.

Use semantic versions in `VERSION` and every plugin manifest. Document user-facing changes under `Unreleased` first. Before a release, regenerate the index, check all manifests, review installation commands and verify the intended source commit. A maintainer must explicitly authorize creating a tag or GitHub Release; no workflow publishes one automatically.

Contributions are provided under [MIT](LICENSE). The Askdodo logo and third-party product names and trademarks belong to their respective owners.

## Maintaining integrity and public drift checks

`repository.py check` also rejects automatic hook/MCP/app declarations in the default manifests, executable or credential-bearing MCP examples, MCP hosts other than the reviewed Askdodo endpoint, obvious PEM private keys and remote-download-to-shell commands in skills. Bundled helper source URLs must remain on the reviewed public Askdodo catalog. These are basic packaging guardrails, not proof that arbitrary code is safe; review implementation changes and any proposed exception explicitly.

The online maintenance tools use `scripts/public_http.py`, which permits only reviewed HTTPS hosts and checks redirect destinations. Add a host only after verifying its purpose and reviewing redirect behavior. `check_web_links.py` explicitly reports skipped authenticated account pages (`keys`, `usage`, `connections`) rather than sending unauthenticated requests to them. Same-repository `blob/main` links are resolved against local files, so a new valid file does not require publishing first.

Run `python3 scripts/contract_watch.py` to compare the documented route set in the public API overview with `catalog/public-contracts.json`. It extracts explicit HTTP method/path documentation and dot-separated relative routes, normalizes the `/api/v1` alias, and preserves `/anthropic/v1/messages`. It compares distinct routes, not page length, line numbers, formatting or every operation-specific schema. It never calls authenticated endpoints. If the overview adds or removes a route, review the official operation contract, update affected skills and then update the reviewed route list/date. MCP OAuth discovery and catalog price/capability monitoring remain separate checks. A public watch failure is a request for maintainer review, not permission to rewrite API examples automatically.
