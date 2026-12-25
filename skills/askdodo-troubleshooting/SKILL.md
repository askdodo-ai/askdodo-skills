---
name: askdodo-troubleshooting
description: Diagnose Askdodo API errors, uncertain submissions, async recovery and billing failures.
---

# Troubleshoot Askdodo API requests

Use the [current error and recovery guide](https://askdodo.com/askdodo-api/overview/) to diagnose the user's actual failure. Begin with existing evidence and read-only checks. Do not reproduce an error by generating new paid output unless execution is authorized.

## Collect a safe diagnostic record

Identify the endpoint, exact model ID, timestamp/timezone, HTTP status, sanitized `error` object, `x-request-id`, `Retry-After`, `x-should-retry`, and whether a job ID or partial stream was received. Keep job IDs private; preserve them for local lookup. Remove authorization headers, API keys, signed input URLs and private content before sharing diagnostics. Do not use verbose curl output that reveals secrets.

Verify the base URL and current model/protocol without a key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=all'
```

Expected OpenAI-compatible base: `https://gateway.askdodo.com/api/v1`. The public catalog host path `/v1/api-models` is different. A successful catalog read does not establish authenticated access or available balance.

## Follow the evidence

| Evidence | Next action |
| --- | --- |
| 400 | Inspect `error.param`, code and model contract; correct unsupported fields. Do not retry a content refusal unchanged. |
| 401 | Check that the environment key is present, current and scoped to Askdodo, without printing it. |
| 402 | Distinguish low available Credits from `api_key_spend_limit_exceeded`. Adding Credits does not fix a key limit. Do not change account spending controls without authorization. |
| 403 | Check account API enablement; direct the user to official account/support controls. |
| 404 | Check exact model, operation, options and job identity; a listed model may be temporarily unavailable, and expired tasks can also be unavailable. Do not rename or replace a model from status alone. |
| 413 / 422 | Inspect size, format, fetch and content codes; fix inputs within the current model contract. Do not assume repeated upload will help. |
| 429 / 503 | `upstream_busy` can indicate temporary upstream capacity failure. Retry only with `Retry-After` and without `x-should-retry: false`, after reconciling uncertain submissions; bound retries to the authorized task. |
| Timeout, disconnect, 5xx, or partial SSE | Inspect existing job and Usage before deciding whether any new submission is safe. |

Parse `error.category`, `code`, `param`, and model-specific `reason`/`limit` where present. A 502 can return a non-JSON proxy body: retain sanitized HTTP status/content type and handle decode failure without replacing the transport error with a JSON parse error. `x-request-id` may be absent. Handle an SSE error event even after HTTP 200; partial usage can be charged.

When a request ID is missing, use authorized `/billing/usage` reads with the same calling key, a narrow UTC `from`/`to` window, exact model and the actual uppercase modality `type` (for example `TEXT` or `DECISION`). Another key cannot locate that request. An empty lookup is not proof that an uncertain POST was never accepted or charged; preserve the uncertainty and do not submit it again automatically.

## Recover existing work first

HTTP 202 is accepted work, not a failed submission. Query an image with `GET /api/v1/images/{jobId}`. Retrieve video with `POST /api/v1/video/retrieve` and `{"model":"RETURNED_MODEL","queue_id":"RETURNED_QUEUE_ID"}`. Use the same authenticated account/key context, obey `Retry-After`, and stop at terminal results. Check the guide for the separate audio polling contract.

Text, embeddings, decisions and synchronous audio are not deduplicated. Do not replay uncertain requests automatically. Image/video deduplication is conditional and time-limited; inspect the current guide and Usage before relying on it. `x-should-retry: false` forbids automatic replay even alongside retry headers. A refunded media job can create a new charge if submitted again.

Return the likely cause with evidence, the smallest correction, status of existing work, and what remains unverified. Never claim a refund, successful generation or resolved billing from an HTTP status alone.

## Interpret a sanitized failure

Illustrative error envelope (not captured from a paid request):

```json
{"error":{"message":"Invalid request parameter","type":"invalid_request_error","code":"unsupported_parameter","param":"web_search_options","category":"invalid_input"}}
```

For a Chat request with that field, remove the unsupported field and use Gateway `web_search` on ordinary converted Responses or Messages web tools with a tool-capable, nonconfidential model if search is required. The catalog's protocols are native declarations, so a missing native `responses` entry is not itself an error. Do not send search tools to the distinct native translation model; its restrictions do not apply to ordinary converted text. Branch on `category`/`code` and `param`, not the human-readable message. Actual optional fields vary; preserve unknown error fields for local analysis without exposing content.

For reconciliation, [**askdodo-billing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) documents authenticated `GET /api/v1/billing/usage/{request_id}`. It sees only the calling key's requests; 404 can also mean the ID belongs to another key. Account-wide Usage UI and key-scoped REST are not interchangeable. An authenticated read requires account access authorization; a public catalog GET does not. [**askdodo-auth**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-auth) / [**askdodo-api-keys**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-api-keys) cover 401/expiry/limits, [**askdodo-chat**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-chat) covers SSE and tools. If unavailable, use the public recovery guide above and signed-in [Usage](https://askdodo.com/askdodo-api/usage/) controls.

For audio generation, `GET /api/v1/audio/generations/{id}` can return HTTP 200 with `status: failed`; inspect `billing_status`. Completed output uses `GET /api/v1/audio/generations/{id}/content` with the same key and expires at the returned `expires_at`. Long transcription uses `GET /api/v1/audio/transcriptions/{id}`, with 202 while processing. Do not confuse HTTP success with task success. Stop bounded polling at a terminal result, expiry or the user's task deadline; preserve the identity for later recovery.
