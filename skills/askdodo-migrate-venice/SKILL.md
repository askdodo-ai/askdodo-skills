---
name: askdodo-migrate-venice
description: Migrate a Venice API integration to Askdodo, checking Venice-specific chat options, exact model operations, asynchronous media responses, and retention differences.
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
{"model":"gemini-4-carbon","messages":[{"role":"user","content":"Describe this migration in one sentence."}],"max_tokens":128,"stream":false}
```

Use `Content-Type: application/json`. Remove `venice_parameters`, Venice model traits such as `most_uncensored`, feature suffixes and E2EE headers. Rebuild only needed features from Askdodo's explicit contract; a successful response does not prove unknown fields were applied. Keep retry automation off during the first controlled trial. Streaming needs SSE error handling and optional `stream_options.include_usage`; interrupted output can be billable.

## Rebuild media handling

Do not repoint Venice native endpoints blindly. Askdodo image generation/editing uses `/images/generations` and `/images/edits`; HTTP 202 means retain the job ID and query `GET /images/{jobId}`. Video uses a reviewed quote followed by a deliberately authorized `/video/queue`, then `/video/retrieve` with the returned `model` and `queue_id`. Follow current `Retry-After` intervals and terminal states. Retrieve returns JSON containing output URLs and expiry information, not raw video bytes. `/video/complete` acknowledges completion; it does not delete output or change retention. Venice deletion flags do not transfer.

Check exact-route privacy and file retention independently; TEE metadata is not proof of client-side E2EE. Prices, balances and DIEM do not transfer. Public catalogs do not spend Credits; generation POSTs can. Review rates and spending controls before authorized execution, inspect Usage after uncertain outcomes, and avoid duplicate paid submissions. Report feature gaps, rollback instructions and checks actually performed, separating metadata checks from authenticated generation.
