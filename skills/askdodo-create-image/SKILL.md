---
name: askdodo-create-image
description: Deliver finished images with Askdodo from a brief or supplied references, including bounded iteration, cost estimates, review, and export.
---

# Askdodo create image

Turn the brief into a concrete image deliverable. Establish purpose, audience, subject, required copy, dimensions/aspect ratios, output count, fidelity constraints, budget and supplied assets. Inspect references; distinguish visual inspiration from an image that must be edited faithfully. Keep source ownership and upload permission clear.

Draft a composition specification: subject scale and position, lighting, material, palette, camera viewpoint, background and text exclusions. Keep exact logos and required text as authorized source assets or deterministic local overlays when fidelity matters. Choose generation for a new scene, editing for preserving supplied content. Explain when the selected model cannot meet dimensions, transparency or exact typography rather than inventing controls.

Estimate the first candidate and an explicit revision allowance. Generate a small useful candidate set within the approved ceiling, inspect each actual image at full size and intended display size, and select with observable reasons. Revise the chosen source with one precise change at a time; record which version was edited. Do not spend the remaining budget merely because it exists.

Deliver originals and requested exports with stable filenames, dimensions, model/settings, and estimated versus settled cost. Verify the file opens, subject fidelity, visible defects, spelling, crop and alpha where requested. Preserve an unmodified source and disclose unmet requirements. Further alternatives require remaining authorization, not an unlimited retry loop.

## Independent execution map

Read the [image catalog](https://gateway.askdodo.com/v1/api-models?type=image), [overview](https://askdodo.com/askdodo-api/overview/) and [prices](https://askdodo.com/askdodo-api/pricing/image/). Match ID + capability + size + input count, supported parameters, file/total limits and privacy; estimate base and extra-input charges for every paid request. Missing prices are unknown. Model quality is not established by price. Examples are request shapes, not authorization.

| Operation | Request and result |
| --- | --- |
| New image | JSON `POST /images/generations`: `model`, `prompt`, `resolution`, supported `aspect_ratio`, `response_format: url` |
| Source edit | Multipart `POST /images/edits`: `model`, local `image` file(s), `prompt` when required, `resolution`, supported `aspect_ratio`, `response_format: url`. JSON base64/data URLs also work; `image` does not accept remote links |
| Async | Add `Prefer: respond-async`; save `job_id`, poll `GET /images/{job_id}?response_format=url` with the same key. HTTP 202 is pending; honor `Retry-After` (normally 2s), stop on terminal result or agreed deadline |
| File | Success contains `data` image items; use actual `url` fields, download under host rules before `expires_at`, without sending the API key to the media host. Query access lasts about seven days |

Use only catalog-listed ratios/quality and one supported output per request; do not invent `n`, seed, masks or alpha support. Multi-image ordering and special controls require the model-specific contract. Default sync waits may still return 202 after generation has run for 60s, excluding upload/preparation.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-image-generation](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-generation) for API details, [askdodo-image-editing](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-editing) for preservation, [askdodo-product-photoshoot](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-product-photoshoot) for commercial sets, [askdodo-social-covers](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-social-covers) for platform crops, and [askdodo-privacy](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) for sensitive sources. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
