---
name: askdodo-privacy
description: Explain Askdodo Anonymous, Private, TEE and E2EE boundaries and inspect exact Developer API text route privacy fields. Use for route privacy screening without treating catalog claims as request verification.
---

Identify the API surface and exact operation before interpreting privacy fields. For Developer API text routes, run from this skill directory:

```sh
python3 scripts/inspect_privacy.py deepseek-v4-1-flash-u-p
python3 scripts/inspect_privacy.py deepseek-v4-1-flash-tee-p
```

The Python 3 helper makes one public catalog GET, requires no key, sends no content, and prints the exact route's `dodo.zero_data_retention`, `dodo.tee` and protocols. Unknown fields stay unknown. Exit 1 means the route was absent/ambiguous or data could not be fetched or interpreted.

Anonymous hides account identity upstream while providers process prompt content. Private addresses retention of inference inputs and outputs after processing. It does not promise offline processing or establish retention rules for uploaded files, generated assets, tools or account, billing, security and support records. TEE describes hardware isolation support. E2EE additionally requires client encryption and verification of the receiving attested environment; a catalog label cannot prove these occurred for a request. Report catalog support as a published claim, not an independent audit.

Do not map Developer API `dodo` fields onto workspace `/v1/models` unchanged: workspace text uses `model_spec.privacy` plus `model_spec.capabilities.supportsTeeAttestation` and `supportsE2EE`. Workspace image/video lists use `model`, `privacy`, and `tee`, and have no E2EE field. For media, inspect the matching current list and exact operation separately; this helper only inspects Developer text routes.

If a user requires verified E2EE, do not send sensitive content based solely on these outputs. Identify the missing request-specific evidence and the client's documented verification workflow. This skill does not implement encryption or attestation.

Read [the privacy explanation](https://askdodo.com/privacy/), [Private route guide](https://askdodo.com/private-ai-api/), and [legal Privacy Policy](https://askdodo.com/privacy-policy/) for the applicable scope. Live source: [Developer text catalog](https://gateway.askdodo.com/v1/api-models?type=text).
