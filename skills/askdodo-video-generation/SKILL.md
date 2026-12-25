---
name: askdodo-video-generation
description: Integrate Askdodo video generation with input checks, quotes, queueing and result retrieval.
---

# Askdodo video generation

Use the [API overview](https://askdodo.com/askdodo-api/overview/) and [live video catalog](https://gateway.askdodo.com/v1/api-models?type=video). This skill is independent of other installed skills. Catalog discovery, a free quote, and paid queue creation are distinct operations.

The shell examples require `curl`; catalog filters and JSON construction require `jq`. Set `ASKDODO_API_KEY` privately before authenticated calls. Example model IDs and prices are public-documentation snapshots, not results of paid end-to-end validation. Replace job variables only with values returned by your own authorized request.

## Choose a complete configuration

Establish the intended scene or transformation, available source files, output duration, resolution, aspect ratio, audio requirements and budget. Inspect supplied media through the host's supported viewer before upload. Honor the host's rules for any music, including music embedded in a video; an audio-capable video model does not establish permission to reproduce a soundtrack.

Read the public catalog without a key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=video' \
  | jq '.data[] | select(.id == "gemini-omni-flash-1-2" and .capability == "t2v" and .resolution == "4k")'
```

The response has `data` rows. The same ID can appear under multiple capabilities and resolutions. Match `id`, `capability`, `input_kind`, `resolution`, `durations`, `parameters` and `input_limits` together. Do not assume text-to-video, image-to-video, reference-video, lip-sync and transformation inputs share a contract. Use only supported aspect ratios, durations, audio values and model-specific controls. Do not interpolate missing price tiers.

For source-based work, validate each file's format, codec, bytes, duration, dimensions and combined limits. Match required roles, start/end frames and reference counts. The overview distinguishes:

- Gateway-fetched `image_url`, `end_image_url`, `video_url`, and lip-sync `audio_url`: HTTPS port 443, public host, no credentials, at most 4096 characters, at most three redirects, final HTTP 200 and no Content-Encoding. Fetching has time/size limits. Signed URLs must remain valid for every permitted retry.
- Upstream-fetched reference fields such as `reference_image_urls` and `reference_audio_urls`: provider fetch rules apply. Do not infer gateway URL rules apply to them.
- Base64/data URL image/video/audio fields: include encoding expansion in total body limits. Wan 3.0 `reference_video_urls` accepts HTTPS only and is gateway-fetched.

Do not make private files public to satisfy an API input requirement. Use authorized local/base64 inputs or approved time-limited access. Seedance IDs containing `seedance-2` reject realistic human faces in input images/videos with `422 content_policy_violation`; repeating the same input does not fix that rejection. Select another permitted model when such inputs are required.

## Estimate and quote without creating a job

Image/video/audio catalog prices are in Credits; one Credit is USD 0.01. Catalog microUSD divided by 1,000,000 is USD. Match duration, input type, resolution, audio and reference surcharges exactly. A dash or absent rate is unknown, not free.

Snapshot checked 2026-12-25: `gemini-omni-flash-1-2`, `t2v`, `4k`, 3 seconds lists 88 Credits (USD 0.88); the row supports `16:9`/`9:16` and audio `true`. This is an example tier, not a universal price or quality recommendation. Refresh before use.

The documented authenticated quote below is free and does not lock a price or start generation:

```sh
curl --fail-with-body -sS \
  'https://gateway.askdodo.com/api/v1/video/quote' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{
  "model": "gemini-omni-flash-1-2",
  "resolution": "4k",
  "duration": 3,
  "input": "text"
}
JSON
```

**The response `quote` is in USD, not Credits.** Build a separate quote body: `model`, `resolution`, `duration`, optional `input` (`text`, `image`, or `video`), and only documented applicable reference/advanced fields. Omit `prompt`, `image_url`, `video_url`, `aspect_ratio`, `audio` and `audio_url`; these queue fields are not accepted by quote. For v2v/lip sync, quote `duration` is the measured input-video length, including fractional seconds.

Keep applicable `seed`, `negative_prompt`, `prompt_extend` and `audio_setting` identical between quote and queue: they can select a different eligible channel and price. `audio_setting` is a model-specific control, distinct from the queue's `audio` toggle. Do not copy the quote-only `input` selector into queue; use actual source fields there, and omit queue `duration` when `video_url` determines it. Validate queue aspect/audio against the row separately. The price locks at job creation, so a quote is still an estimate.

## Submit only an authorized paid job

Ensure the user authorized generation, source upload, settings, request count and spend. Browsing, quoting or preparing a script alone is not paid authorization. Keep `ASKDODO_API_KEY` in the environment or host secret mechanism; do not print it, commit it, or send it to media-download hosts. Review the row's privacy for confidential inputs: anonymous hides identity, not content; TEE alone is not verified end-to-end encryption.

After authorization, this published configuration submits one job:

```sh
curl --fail-with-body -sS -i --max-time 180 \
  'https://gateway.askdodo.com/api/v1/video/queue' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{
  "model": "gemini-omni-flash-1-2",
  "prompt": "An original three-second shot of sunlight moving across an empty garden, a slow camera drift, natural ambience, no music",
  "resolution": "4k",
  "duration": 3
}
JSON
```

Immediately save returned `model` and `queue_id` privately, plus response headers. They are the identity for retrieval; use the returned model rather than a family nickname. Do not emit sensitive prompts, sources or job identifiers in public logs.

## Poll the existing job

```sh
# MODEL and QUEUE_ID are the values returned by queue creation.
jq -n --arg model "$MODEL" --arg queue_id "$QUEUE_ID" \
  '{model: $model, queue_id: $queue_id}' \
  | curl --fail-with-body -sS -i \
      'https://gateway.askdodo.com/api/v1/video/retrieve' \
      -H "Authorization: Bearer $ASKDODO_API_KEY" \
      -H 'Content-Type: application/json' --data-binary @-
```

Retrieval is a POST **query** and never charges again. HTTP 200 with `status: PROCESSING` is still running; obey `Retry-After` (normally 5 seconds). On `COMPLETED`, inspect actual output fields, download/preview using the host's allowed media workflow and observe `expires_at`. `POST /video/complete` with the same identity is optional; it neither deletes output nor changes retention. Do not call it to cancel or avoid charges.

Stop at completion, terminal error, expiry or the agreed waiting deadline. A video can run for up to one hour, then fail/refund with `generation_timeout`. If still running at the task deadline, report its state and resume instructions instead of starting another job. Queries stop working about seven days after creation; already returned links follow `expires_at`. Deliver the actual result plus model, settings and estimated versus observed cost.

## Recover safely

- `400`/`413`/`422`: repair parameters, size, inaccessible links or rejected content. `input_fetch_failed` means the input could not be fetched. Do not retry unchanged policy rejections.
- `401`/`403`: repair access privately. `402`: distinguish insufficient Credits from `api_key_spend_limit_exceeded`; neither permits an automatic top-up or account-limit change.
- `429`/`503` with `Retry-After`: retry after the interval within a bounded budget unless `x-should-retry: false` says stop.
- A terminal query error with `error.job_id` and `x-should-retry: false` means stop; refunds may still be processing.
- Timeout/disconnect does not prove rejection. Query the saved identity or check Usage first. With no recoverable ID, the documented recovery for an approved request is the same content and key within 10 minutes, which deduplicates. Do not change the prompt as a retry mechanism. Refunding/refunded jobs are excluded and resubmission creates a new charge.

## Tool discovery and navigation

If Askdodo MCP is connected, inspect the runtime tool list and schemas; use only a tool that actually supports the selected operation. Do not guess tool names or assume a free catalog call authorizes generation. The REST examples above remain the fallback.

[askdodo-create-video](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-create-video) for assembly, [askdodo-video-budget](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-budget) for project totals, [askdodo-video-cost](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost) for exact text-only estimates, and [askdodo-explainer-video](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-explainer-video) for narration-led production. Navigate by installed skill name; no sibling installation is required.

## Implementation reference

Read [references/typescript-lifecycle.md](references/typescript-lifecycle.md) when you need bounded TypeScript polling/download and operation-specific multi-asset request construction. Examples are not evidence of paid end-to-end execution or permission to spend.
