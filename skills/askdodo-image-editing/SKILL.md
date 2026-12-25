---
name: askdodo-image-editing
description: Edit user-supplied images through the Askdodo API, including reference validation, model-specific input roles and limits, price estimation, and asynchronous edit retrieval. Use for Askdodo image-to-image work rather than text-only image creation.
---

# Askdodo image editing

Read the [API overview](https://askdodo.com/askdodo-api/overview/) and [live image catalog](https://gateway.askdodo.com/v1/api-models?type=image). This standalone skill does not grant permission to upload private material or spend Credits.

The shell examples require `curl`; catalog filters and JSON construction require `jq`. Set `ASKDODO_API_KEY` privately before authenticated calls. Example model IDs and prices are public-documentation snapshots, not results of paid end-to-end validation. Replace job variables only with values returned by your own authorized request.

## Prepare the edit

1. Inspect the supplied source images using the host's supported image viewer. Identify the requested change and features to preserve. If access is missing, ask for the actual source rather than reconstructing it.
2. Discover rows with the needed `capability` and `input_kind`. Match the exact ID, operation, `size`, input count, roles, and output count. The same ID can have text and edit rows with different limits.
3. Check `input_limits.image` for MIME type, bytes, dimensions, pixel count, required count and role order; check `max_total_bytes` too. Base64 expands binary data by about one third. Obey prompt `mode`: required, optional, or none. Some image operations do not accept a prompt.
4. Verify controls from `parameters`. Do not assume masks, strength, seed, arbitrary aspect ratios, or multi-output `n` are supported. When a contract is unclear, read the model's published example before submitting; do not infer it from another provider.

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=image' \
  | jq '.data[] | select(.id == "flux-3" and .capability == "i2i" and .size == "1K")'
```

The `image` field accepts multipart binary files or JSON base64/data URLs, **not remote links**. Prefer multipart for local source files to avoid base64 expansion. For multiple images, obtain the model's documented field arrangement and role order instead of guessing repeated field names. Do not upload sources to a public host merely to make them accessible.

## Cost and privacy before upload

Match the edit price, resolution, actual image count and `extra_input_image_price_microusd`; additional-input rules can differ. Show the exact published base tier plus any applicable extra-input charge, not an invented generic formula. Divide microUSD by 1,000,000 for USD; one Credit is USD 0.01. Missing pricing means unconfirmed, not free.

Snapshot checked 2026-12-25: `flux-3`, `i2i`, `1K`, one output, one input lists 14 Credits (USD 0.14), with zero extra-input unit price in that row. The live row lists JPEG/PNG/WebP inputs, up to 20,000,000 bytes per image, 16,000,000 pixels, side at most 4096, and 26,214,400 total request bytes. Refresh these fields before use. The [Flux 3 page](https://askdodo.com/askdodo-api/models/image/flux-3/) publishes its operation tiers.

Before paid submission, ensure the user authorized this edit, source upload, configuration and spend. Setup or an estimate alone is not authorization. Use environment-provided `ASKDODO_API_KEY`; never print or commit it. Do not expose private sources, prompts, job IDs or signed output links in public logs. Review privacy before submitting sensitive sources: anonymized provider identity still allows provider content processing; private content retention does not mean account/billing records vanish.

## Submit one approved edit

This example requires the user's local `input.png`; replace that path and inspect the source first. `curl` constructs the multipart boundary, so do not set a JSON Content-Type header.

```sh
curl --fail-with-body -sS -i --max-time 180 \
  'https://gateway.askdodo.com/api/v1/images/edits' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Prefer: respond-async' \
  -F 'model=flux-3' \
  -F 'image=@input.png' \
  --form-string 'prompt=Change the background to a pale sage wall; preserve the subject, composition and material detail.' \
  -F 'resolution=1K' \
  -F 'response_format=url'
```

Persist the returned `job_id` and response headers privately. `202` means accepted, including when the default synchronous wait expires; it is not a reason to submit again. Large edits benefit from `Prefer: respond-async`. Body reading, upload and preparation are outside the default 60-second generation wait.

## Poll, inspect, and deliver

```sh
# JOB_ID is the original returned job_id; this query does not charge again.
curl --fail-with-body -sS -i \
  "https://gateway.askdodo.com/api/v1/images/$JOB_ID?response_format=url" \
  -H "Authorization: Bearer $ASKDODO_API_KEY"
```

Poll at `Retry-After` (normally 2 seconds), preserving the same key. The default query format is `b64_json`; use the shown query for a URL. Stop at success, terminal failure, expiry or an agreed waiting deadline. Do not call `images/edits` as a polling operation. Jobs become unqueryable about 7 days after creation; returned links expire according to `expires_at`.

Inspect the actual result against the edit and preservation requirements. Deliver the image or accessible result link and explain observable deviations. A further creative revision is another paid request; keep it within the user's authorization. Do not forward the bearer key to a result CDN.

## Failure and uncertain state

- Validation/size/fetch errors: inspect status and error code, then repair the input. A policy rejection is not transient. Do not blindly retry it.
- `401`/`403`: resolve access safely. `402`: inspect balance versus `api_key_spend_limit_exceeded`; changing limits or purchasing Credits requires separate authorization.
- Respect `Retry-After` on `429`/`503`, but `x-should-retry: false` overrides retries. Stop after a bounded retry budget and report the actual state.
- `error.job_id` with `x-should-retry: false` is a failed/refunding job; stop. Refunds are asynchronous.
- On timeout or disconnect, query the saved ID or inspect Usage first. If an approved submission has no ID, identical content with the same key within 10 minutes uses documented deduplication. Do not alter prompt/files while recovering. Refunded or refunding jobs are excluded; resubmitting creates a new charge.

## Tool discovery and navigation

If Askdodo MCP is connected, inspect the runtime tool list and schemas; use only a tool that actually supports the selected operation. Do not guess tool names or assume a free catalog call authorizes generation. The REST examples above remain the fallback.

[askdodo-image-generation](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-generation) for text-only work, [askdodo-create-image](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-image) for iterative delivery, [askdodo-product-photoshoot](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-product-photoshoot) for fidelity review, and [askdodo-privacy](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) for source handling. Navigate by installed skill name; no sibling installation is required.

## Multi-image and mask requests

The Askdodo image API contract; consult the [overview](https://askdodo.com/askdodo-api/overview/) and current model page documents JSON `image` as one base64/data URL or an ordered array; multipart uses repeated `image` or `image[]` file parts. Do not mix multipart files with JSON inputs. Image-role order still comes from the exact row. A two-reference request is constructed as `-F 'image=@product.png' -F 'image=@background.png'` only when that row accepts two inputs and those roles.

A documented inpainting `mask` is a PNG with alpha and exactly the first image's dimensions; pixels with alpha below 128 are redrawn. It is not counted against maximum input-image count but is billed as one extra input image. This is limited to the explicitly documented GPT Image edit models and medium-or-higher tiers; recheck the current public contract and exact catalog before sending. The read-only image helper intentionally excludes masks; add the separately published mask surcharge explicitly instead of disguising the mask as a regular image count. Unsupported mask combinations reject before charging. A mask does not imply editable strength or arbitrary region controls.

## Implementation reference

Read [references/typescript-edit.md](references/typescript-edit.md) when you need a multipart TypeScript edit example with ordered multi-image handling. Examples are not evidence of paid end-to-end execution or permission to spend.
