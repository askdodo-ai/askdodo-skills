---
name: askdodo-image-generation
description: Generate new images from text through the Askdodo API, including current model discovery, per-image cost estimates, submission, and asynchronous result retrieval. Use when the user chooses Askdodo for image creation; use image editing for supplied source images.
---

# Askdodo image generation

Use the [API overview](https://askdodo.com/askdodo-api/overview/) and [live image catalog](https://gateway.askdodo.com/v1/api-models?type=image) as the contract. This skill is standalone. Examples below are request templates, not permission to spend Credits.

The shell examples require `curl`; catalog filters and JSON construction require `jq`. Set `ASKDODO_API_KEY` privately before authenticated calls. Example model IDs and prices are public-documentation snapshots, not results of paid end-to-end validation. Replace job variables only with values returned by your own authorized request.

## Select the exact operation

1. Establish the subject, composition, output dimensions or aspect ratio, number of independent outputs, and budget. Do not invent a model quality ranking.
2. Read the unauthenticated catalog before selecting a model. It returns `data`; a model ID can appear in several rows. Match `id`, `capability: t2i`, `input_kind`, and `size` together, then inspect `input_limits`, `parameters`, `output_count`, `privacy`, and `pricing`.
3. Use only listed parameter values. Catalog `size` corresponds to the request's `resolution` in the published example. Do not pass the entire catalog row as a request or assume OpenAI image parameters such as `n`, `quality`, or arbitrary pixel sizes work.

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=image' \
  | jq '.data[] | select(.id == "chroma-u-p" and .capability == "t2i" and .size == "1K")'
```

Catalog reads are free and need no key. The shorter SDK list at `https://gateway.askdodo.com/api/v1/models?type=image` does not replace the richer pricing and limits catalog.

## Estimate, then submit within authorization

Calculate from the matching row's per-image price and output count; sum independent requests. `pricing.price_microusd / 1000000` is USD. One Credit is USD 0.01. A missing rate is unknown, never zero. Do not substitute a family-level “from” price or interpolate unsupported tiers.

Snapshot example checked 2026-12-25: `chroma-u-p`, text input, `1K`, one output is 2 Credits (USD 0.02). Refresh the live row before use. Image job creation locks its price and charges once. No documented image quote endpoint is established here; do not invent one.

Present the model, configuration, estimate and number of paid requests. An authorized generation request can proceed within its stated budget; model browsing, setup, estimates, or a request to write code do not authorize paid generation. Obtain missing spend authorization before submission.

Use `ASKDODO_API_KEY` supplied through the environment or the host's secret mechanism. Never ask the user to paste a key into a public document, echo it, enable shell tracing, or commit credentials. The API and workspace share account Credits. Do not create keys or change account limits as part of generation.

After authorization, this example based on the public documentation submits one image asynchronously:

```sh
curl --fail-with-body -sS -i --max-time 180 \
  'https://gateway.askdodo.com/api/v1/images/generations' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'Prefer: respond-async' \
  --data-binary @- <<'JSON'
{
  "model": "chroma-u-p",
  "prompt": "An original editorial photograph of a ceramic teapot on linen, soft morning light, no lettering",
  "resolution": "1K",
  "response_format": "url"
}
JSON
```

Preserve status, headers, body and returned `job_id` in private task state. Do not log sensitive prompts or bearer headers. For confidential prompts, review the chosen row's privacy and the [privacy explanation](https://askdodo.com/askdodo-api/overview/): anonymous identity does not imply zero content retention; TEE does not by itself establish end-to-end encryption.

## Retrieve and deliver

- `202` is accepted work, not failure. Poll `GET /api/v1/images/{job_id}?response_format=url` with the same API key and obey `Retry-After` (normally 2 seconds). Querying does not charge again.
- Without `Prefer: respond-async`, a request waits up to 60 seconds after body reading, then can still return `202`. Upload and preparation add time; a 60-second client timeout is insufficient evidence of failure.
- The query defaults to `b64_json`; explicitly request `url` for a link. On success, inspect the returned image data and `expires_at` rather than inventing a result schema. Download through the host's permitted media workflow before expiry when appropriate. Do not forward API authorization to an unrelated download host.

```sh
# Set JOB_ID to the returned private job_id. This is a query, not a new generation.
curl --fail-with-body -sS -i \
  "https://gateway.askdodo.com/api/v1/images/$JOB_ID?response_format=url" \
  -H "Authorization: Bearer $ASKDODO_API_KEY"
```

Stop polling at success, terminal failure, expiry, or the task's agreed waiting limit. If still processing, report the private job reference and how to resume. Image queries expire about 7 days after creation; already issued links follow their own `expires_at`. Return the actual image or accessible result link, exact model/settings, and observed usage when available. Distinguish estimated from settled cost.

## Recover without duplicate spending

- `400`, `413`, or `422`: inspect validation/input/policy details; repair the cause instead of blindly resubmitting. A content-policy rejection requires changing the input.
- `401`/`403`: fix credentials/access without exposing the key. `402`: distinguish insufficient Credits from `api_key_spend_limit_exceeded`; do not top up or change limits automatically.
- `429`/`503` with `Retry-After`: wait and retry only when `x-should-retry` is not `false`, within a bounded retry budget.
- `error.job_id` with `x-should-retry: false`: stop; the failed job is refunded or refunding. Refunds can settle asynchronously.
- An interrupted submission may already exist. Query its ID or inspect Usage first. For an approved image request with no recoverable ID, the documented recovery is the identical payload with the same key within 10 minutes; deduplication returns the existing job or creates one once. Do not change the prompt during recovery. Failed/refunding/refunded jobs are excluded, so resubmitting them creates a new paid job and requires authorization for that new attempt.

## Tool discovery and navigation

If Askdodo MCP is connected, inspect the runtime tool list and schemas; use only a tool that actually supports the selected operation. Do not guess tool names or assume a free catalog call authorizes generation. The REST examples above remain the fallback.

[askdodo-create-image](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-image) for creative delivery, [askdodo-image-editing](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-editing) for source preservation, [askdodo-product-photoshoot](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-product-photoshoot) for product sets, and [askdodo-social-covers](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-social-covers) for platform assets. Navigate by installed skill name; no sibling installation is required.

## Read-only cost helper

Use [scripts/image_cost.py](scripts/image_cost.py) with Python 3 standard library, no key: `python3 scripts/image_cost.py --model chroma-u-p --capability t2i --size 1K --jobs 3`. Edits require exact `--inputs`; it validates published count bounds and adds charges above the row's included `input_image_count`. Only one-output per-image rows and default controls are supported. No file is uploaded, and the helper does not validate actual file dimensions or authorize generation. Unsupported/ambiguous configurations exit 2 without a guessed total.

## Implementation reference

Read [references/python-lifecycle.md](references/python-lifecycle.md) when you need a bounded standard-library submission/poll/download example. Examples are not evidence of paid end-to-end execution or permission to spend.
