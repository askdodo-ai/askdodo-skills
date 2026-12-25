---
name: askdodo-troubleshooting
description: Diagnose failed or uncertain Askdodo API requests, streaming errors, asynchronous jobs, authentication, limits, and billing without blindly repeating paid submissions.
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
| 404 | Check exact model, operation, options and job identity; expired tasks can also be unavailable. |
| 413 / 422 | Inspect size, format, fetch and content codes; fix inputs within the current model contract. Do not assume repeated upload will help. |
| 429 / 503 | Retry only with `Retry-After` and without `x-should-retry: false`; bound retries to the authorized task. |
| Timeout, disconnect, 5xx, or partial SSE | Inspect existing job and Usage before deciding whether any new submission is safe. |

Parse `error.category`, `code`, `param`, and model-specific `reason`/`limit` where present. Some proxy responses are not JSON. Handle an SSE error event even after HTTP 200; partial usage can be charged.

## Recover existing work first

HTTP 202 is accepted work, not a failed submission. Query an image with `GET /api/v1/images/{jobId}`. Retrieve video with `POST /api/v1/video/retrieve` and `{"model":"RETURNED_MODEL","queue_id":"RETURNED_QUEUE_ID"}`. Use the same authenticated account/key context, obey `Retry-After`, and stop at terminal results. Check the guide for the separate audio polling contract.

Text, embeddings, decisions and synchronous audio are not deduplicated. Do not replay uncertain requests automatically. Image/video deduplication is conditional and time-limited; inspect the current guide and Usage before relying on it. `x-should-retry: false` forbids automatic replay even alongside retry headers. A refunded media job can create a new charge if submitted again.

Return the likely cause with evidence, the smallest correction, status of existing work, and what remains unverified. Never claim a refund, successful generation or resolved billing from an HTTP status alone.
