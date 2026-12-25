---
name: askdodo-migrate-venice
description: Migrate Venice integrations to Askdodo with model, media lifecycle and retention checks.
---

# Migrate Venice to Askdodo

Read the [official migration guide](https://askdodo.com/askdodo-api/guides/migrate-from-venice/) and [current operation guide](https://askdodo.com/askdodo-api/overview/). Identify chat versus native image/video calls and inspect features the application depends on. Preserve existing configuration for rollback and restrict changes to the user's chosen integration. This skill is self-contained.

## Map capabilities, not just names

Inspect public destination metadata without a key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=all'
```

Documented candidates include Venice `gemini-4-carbon` → Askdodo `gemini-4-carbon`, and Venice `seedance-2-5-text-to-video-basic` → Askdodo `seedance-2-5-u`. Revalidate every candidate in current catalogs. Match the protocol, context/output limits, tools, vision and structured output; match media operation, duration, resolution, audio and reference support. One Askdodo video ID may cover multiple operations. Similar names do not establish identical behavior.

## Update connection and chat

Replace `https://api.venice.ai/api/v1` with `https://gateway.askdodo.com/api/v1`. Store a separate `ASKDODO_API_KEY` server-side. Direct HTTP uses `Authorization: Bearer $ASKDODO_API_KEY`; OpenAI SDKs receive the raw key. Do not forward the Venice key, put secrets in browser code, or record them in prompts or commits.

Begin with the body below at `POST /api/v1/chat/completions`, after verifying the model:

```json
{"model":"gemini-4-carbon","messages":[{"role":"user","content":"Describe this migration in one sentence."}],"max_tokens":1024,"stream":false}
```

Use `Content-Type: application/json`. Remove `venice_parameters`, Venice model traits such as `most_uncensored`, feature suffixes and E2EE headers. Rebuild only needed features from Askdodo's explicit contract; a successful response does not prove unknown fields were applied. Keep retry automation off during the first controlled trial. Streaming needs SSE error handling and optional `stream_options.include_usage`; interrupted output can be billable.

## Rebuild media handling

Do not repoint Venice native endpoints blindly. Askdodo image generation/editing uses `/images/generations` and `/images/edits`; HTTP 202 means retain the job ID and query `GET /images/{jobId}`. Video uses a reviewed quote followed by a deliberately authorized `/video/queue`, then `/video/retrieve` with the returned `model` and `queue_id`. Follow current `Retry-After` intervals and terminal states. Retrieve returns JSON containing output URLs and expiry information, not raw video bytes. `/video/complete` acknowledges completion; it does not delete output or change retention. Venice deletion flags do not transfer.

Check exact-route privacy and file retention independently; TEE metadata is not proof of client-side E2EE. Prices, balances and DIEM do not transfer. Public catalogs do not spend Credits; generation POSTs can. Review rates and spending controls before authorized execution, inspect Usage after uncertain outcomes, and avoid duplicate paid submissions. Report feature gaps, rollback instructions and checks actually performed, separating metadata checks from authenticated generation.

## Implement and verify the migration

Use this server-side Python connection with the exact current compatible destination ID; it creates no request until `create` is invoked. Reuse the project's OpenAI dependency:

```python
import os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
                base_url='https://gateway.askdodo.com/api/v1',
                max_retries=0, timeout=120)
# Paid-capable; execute only within authorized inference scope.
result = client.chat.completions.create(model='gemini-4-carbon',
    messages=[{'role': 'user', 'content': 'Hello'}], max_tokens=1024)
choice = result.choices[0]
message, usage = choice.message, result.usage
if choice.finish_reason != 'stop' or not (message.content or '').strip():
    raise RuntimeError('Incomplete trial: inspect usage and output; do not automatically resubmit')
```

For both examples, require `finish_reason == 'stop'` and nonempty content before accepting the migration. A 2026-12-25 trial with a 128-token allowance returned HTTP 200 with `finish_reason: length` and empty content; 1024 succeeded for the checked `gemini-4-carbon` trial. Reasoning also consumes the allowance and can be billed. This limit is not guaranteed to suffice for every prompt or future model configuration. Inspect usage and obtain any additional spend authorization before a larger trial; do not append or resubmit automatically.

Prepare the code/configuration diff first, preserve the old provider configuration for rollback, and run existing local validation without new paid inference by default. For an authorized trial, bound input/output and request count; verify response shape, tool/SSE behavior, usage and final cost. Roll back if a required capability or privacy condition is unmet; a 200 alone is not acceptance. Do not forward old account balances, provider-specific payment/identity settings, keys or unsupported request parameters.

Use [**askdodo-auth**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-auth), [**askdodo-models**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-models), [**askdodo-text-routing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-text-routing), [**askdodo-chat**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-chat), [**askdodo-billing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) and [**askdodo-troubleshooting**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-troubleshooting) by name as needed. These are optional; if absent use the public operation guide and direct HTTP in this skill. Keep existing request/job IDs private when recovering uncertain work. For Responses or coding-tool integration distinguish native declarations from Gateway conversion: ordinary Chat-capable models can use converted Responses/Messages, while native translation retains its separate constraints. Verify the client's required feature subset rather than requiring native `responses` membership or assuming complete upstream parity. Return the change, route evidence, unresolved feature gaps, actual checks and rollback steps.
