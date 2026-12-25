---
name: askdodo-product-photoshoot
description: Create an Askdodo product image set from authorized product photographs, preserving identity across backgrounds, details, and channel exports.
---

# Askdodo product photoshoot

Start by inspecting the actual product photos. Record immutable features: silhouette, dimensions/proportions, color, material, seams, control placement, label wording, logos and supplied variants. Ask for missing views when they are essential; an unseen rear panel must not be represented as a verified product feature. Establish channel dimensions, background requirements, intended claims and budget.

Plan a shot matrix before generating: clean hero, use-context scene, evidence-backed detail and a channel-specific crop only where useful. Each row records source, composition, allowed changes, aspect ratio, model, fee and output filename. Product consistency usually requires image editing or references; text-only generation cannot be budgeted as an equivalent substitute. Count extra input images under the actual tier.

Use one approved hero to verify preservation before expanding the set. Give the product a stable scale, lighting family and color reference; change the environment without redesigning the product. Do not invent certificates, accessories, safety marks, performance claims, ingredients or additional variants. If label text is critical, retain an authorized clean label as a local compositing layer rather than repeatedly regenerating misspellings.

Review every result side by side with its source at full resolution: contour, number of parts, ports, color, texture, branding, shadows and reflections. Reject an image that is attractive but misrepresents the item. A correction is a targeted new request only within the revision allowance. Export the specified backgrounds/crops; verify actual dimensions, no accidental alpha, legible labels and unclipped product. Deliver selected originals, exports, a source-to-output manifest and costs; label any conceptual view clearly.

## Example: a four-image insulated bottle set

Given a front photo and authorized label detail, preserve the cap geometry, red color, logo and volume marking. A useful shot plan is:

| Output | Source and change | Composition | Acceptance |
| --- | --- | --- | --- |
| `bottle-hero.png` | Front photo; replace background only | 1:1, full bottle, clean pale backdrop | Original cap, contour and label unchanged; no extra accessories |
| `bottle-desk.png` | Approved hero; desk context | 4:5, subject left with copy space | Bottle scale plausible, no liquid/cap redesign |
| `bottle-detail.png` | Actual label/detail source | 1:1 close-up | Only sourced features; exact required text from authorized overlay if needed |
| `bottle-story.png` | Approved desk image, recast for vertical | 9:16, bottle clear of interface zones | No crop through logo/cap, product visible at small size |

A scoped hero edit after authorization:

```sh
curl --fail-with-body -sS -i https://gateway.askdodo.com/api/v1/images/edits \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -H 'Prefer: respond-async' \
  -F 'model=flux-3' -F 'image=@bottle-front.png' -F 'resolution=1K' \
  -F 'aspect_ratio=1:1' -F 'response_format=url' \
  --form-string 'prompt=Replace only the backdrop with a clean light gray studio background. Preserve the bottle silhouette, cap, red finish, logo and label exactly. No accessories or new text.'
```

Verify the live Flux row supports this configuration, estimate four separate outputs plus the explicit replacement allowance, and inspect the hero before paying for dependent scenes. The detail source cannot authorize inventing a rear view.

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

[askdodo-image-editing](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-image-editing) for edit contracts, [askdodo-create-image](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-image) for candidate selection, [askdodo-social-covers](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-social-covers) for promotional variants, and [askdodo-privacy](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) for confidential launches. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
