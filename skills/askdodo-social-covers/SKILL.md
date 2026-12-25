---
name: askdodo-social-covers
description: Produce platform cover and thumbnail variants with Askdodo, including truthful visual hooks, readable copy, safe crops, and final exports.
---

# Askdodo social covers

Establish the source story/video, target platforms, actual requested pixel sizes, headline language, audience and brand assets. If a video is provided, inspect representative authorized frames and choose one that reflects the content. Do not invent a sensational event or product capability to make a more clickable image. Confirm source rights and upload scope.

Build two or three meaningfully different concepts only if the authorized budget permits: each has one visual subject, a short truthful headline and a hierarchy that survives a small preview. Map separate horizontal, square and vertical compositions instead of stretching one raster. Platform UI overlays and safe zones change; use the user's current template or verify current platform specifications when exact compliance matters. Do not label a generic margin as an official platform rule.

Generate backgrounds or edit selected frames using the exact model's supported aspect ratios. Keep exact typography and logos in local layout/compositing when needed; treat the generated background and editable text as separate deliverables when practical. Estimate every variant and revision, including reference charges; do not assume one request returns all crops.

Inspect at export size and thumbnail scale. Check headline spelling and contrast, facial/product fidelity, essential content outside overlays, crop behavior and correspondence to the actual story. Compare candidates visually without promising engagement or A/B results. Export the requested formats with clear platform/version names and include small previews, editable copy/layout notes where available, actual dimensions and cost. Correct only failed variants; preserve approved ones.

## Example: one workshop story in two formats

For an authorized clip about restoring a wooden chair, a truthful hook is “One chair, three repairs,” supported by a representative frame. Plan separate 16:9 and 9:16 layouts: in horizontal, place the chair left and a short title right; in vertical, place the chair centrally with title above and spare lower space for the user's platform UI template. These are design choices, not official platform safe-zone measurements.

Record exact requested pixels separately from model resolution tiers. A 1K generation is not a promise of the platform's final pixel dimensions. Produce a background with no baked text and apply the authorized headline/logo locally if precise lettering matters. Keep an editable title layer where possible.

```json
{"model":"flux-3","prompt":"Create an original cover background inspired by an authorized chair restoration workshop: one repaired wooden chair on the left, warm workshop light, uncluttered empty wall on the right for a title, no lettering or logos","resolution":"1K","aspect_ratio":"16:9","response_format":"url"}
```

After checking the live row and authorization, send that body to `/images/generations`; for preservation of the actual chair, use `/images/edits` with the supplied frame instead. The vertical version needs its own composition, not a stretched horizontal result. Inspect a preview reduced to roughly one tenth of final width and the intended mobile placement: title readable without zoom, chair recognizable, no key feature under UI. Export the actual requested horizontal/vertical sizes, full originals and small previews with a cover manifest listing title, crop and cost. Do not assert measured engagement improvements.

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

[askdodo-create-image](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-image) for end-to-end creation, [askdodo-image-editing](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-editing) for frame edits, [askdodo-product-photoshoot](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-product-photoshoot) for product fidelity, and [askdodo-billing](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) for usage reconciliation. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
