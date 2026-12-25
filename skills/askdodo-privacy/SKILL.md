---
name: askdodo-privacy
description: Explain Askdodo Anonymous, Private, TEE and E2EE boundaries and inspect exact Developer API text route privacy fields. Use for route privacy screening without treating catalog claims as request verification.
---

Identify the API surface and exact operation before interpreting privacy fields. For Developer API text routes, run from this skill directory:

```sh
python3 scripts/inspect_privacy.py deepseek-v4-1-flash-u-p
python3 scripts/inspect_privacy.py deepseek-v4-1-flash-tee-p
```

The Python 3 helper makes one public catalog GET, requires no key, sends no content, and prints the exact route's `dodo.zero_data_retention`, `dodo.tee` and native protocols. Ordinary Chat-capable routes may also use Gateway-converted Responses/Messages; conversion does not change the published model retention/TEE claims or establish tool-provider privacy. Unknown fields stay unknown. Exit 1 means the route was absent/ambiguous or data could not be fetched or interpreted.

Anonymous hides account identity upstream while providers process prompt content. Private addresses retention of inference inputs and outputs after processing. It does not promise offline processing or establish retention rules for uploaded files, generated assets, tools or account, billing, security and support records. TEE describes hardware isolation support. E2EE additionally requires client encryption and verification of the receiving attested environment; a catalog label cannot prove these occurred for a request. Report catalog support as a published claim, not an independent audit.

Do not map Developer API `dodo` fields onto workspace `/v1/models` unchanged: workspace text uses `model_spec.privacy` plus `model_spec.capabilities.supportsTeeAttestation` and `supportsE2EE`. Workspace image/video lists use `model`, `privacy`, and `tee`, and have no E2EE field. For media, inspect the matching current list and exact operation separately; this helper only inspects Developer text routes.

If a user requires verified E2EE, do not send sensitive content based solely on these outputs. Identify the missing request-specific evidence and the client's documented verification workflow. This skill does not implement encryption or attestation.

Read [the privacy explanation](https://askdodo.com/privacy/), [Private route guide](https://askdodo.com/private-ai-api/), and [legal Privacy Policy](https://askdodo.com/privacy-policy/) for the applicable scope. Live source: [Developer text catalog](https://gateway.askdodo.com/v1/api-models?type=text).

## Screen a workflow, not just the inference row

Before sending sensitive data, identify each recipient: local client/logging, gateway, inference provider, search/page-fetch provider and any reference/output storage. A Private inference route does not automatically establish retention guarantees for web tools, uploaded files or exported vectors. Images/video job queries normally expire about 7 days after creation; already returned download links have their own `expires_at`. Audio-generation output and async-transcription retention have separate rules in the operation guide. Downloading an asset or calling `/video/complete` does not erase it upstream.

A route evidence record should contain exact ID, client API surface, native-versus-converted mode and operation, current source/fetch time, explicit privacy fields, required protection and any unverified stage. Do not infer protection from a suffix or content-policy label. A conflicting or missing field stays unresolved; do not replace it with the model family's reputation.

Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) / [**askdodo-choose-model**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-choose-model) to find routes meeting explicit metadata requirements, [**askdodo-web-search**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-web-search) for external retrieval boundaries, and [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) for operational records. If absent, the live text catalog and public privacy references above are sufficient; no sibling script is required. Deliver the evidence and unknowns without submitting private sample content merely to validate a privacy claim.
