---
name: askdodo-video-cost
description: Estimate exact Askdodo video duration tiers or identify configurations needing a quote.
---

Collect the exact model ID, operation, input kind, resolution, duration, aspect ratio, audio setting, number of clips and reference inputs. This helper covers only `t2v` + `text`, no-reference jobs with explicitly published default aspect/audio settings. Use the full quote workflow for other operations or inputs.

Run from this skill directory with Python 3; the public GET requires no key and spends no Credits:

```sh
python3 scripts/video_cost.py --model seedance-2-5-u --model seedance-2-5-flash-u --seconds 5 --seconds 10 --resolution 720p --aspect-ratio 16:9 --audio true --clips 1
```

`--model` and `--seconds` may be repeated, allowing a comparison of multiple independent tiers. The helper matches exact ID, `capability=t2v`, `input_kind=text` and resolution, verifies supported/default aspect/audio values and no required non-text inputs, checks the billing unit/method, then uses exactly one matching `durations[].duration_seconds` price in microUSD. One million microUSD equals USD 1; one Account Credit equals USD 0.01. Multiply a matched per-clip rate by clip count only.

Never extrapolate, interpolate or assume 10 seconds costs twice 5 seconds. Do not pick the first row for an ID: IDs recur across capabilities and resolutions. Supported parameter values are not necessarily matching prices. This helper conservatively returns `quote_required` for nondefault aspect/audio settings, absent audio declarations, missing tiers, reference-required routes and ambiguous or unsupported rows. It does not silently substitute settings. Exit 2 means any combination requires a quote; exit 1 means fetching or interpreting the catalog failed. Do not turn a partial result into a complete total.

For a quote-required combination, follow the current [video pricing and model details](https://askdodo.com/askdodo-api/models/video/) and the quote's own schema: `model`, `resolution`, `duration`, optional `input` selector, and documented applicable reference/advanced fields. Omit queue-only `prompt`, `image_url`, `video_url`, `aspect_ratio`, `audio` and `audio_url`; validate aspect/audio separately. Keep applicable `seed`, `negative_prompt`, `prompt_extend` and `audio_setting` consistent with the planned queue, since they can change channel selection and price. `audio_setting` is distinct from `audio`, and the quote-only `input` selector does not belong in queue. Keep references, editing and other extra services explicit. A quote or catalog estimate does not lock the future job price. This helper never submits a quote or generation request.

Return exact configurations, independent tier prices, USD/Credits, source and fetch time, plus every unpriced reason. Each priced row includes `credits_total` for the same clip count as `usd_total`, and `source_conditions` records the matched catalog operation, input kind, resolution, duration, default aspect/audio, no-reference condition and billing unit/price. These are taken from the one fetched catalog, with no extra model-detail request. Sources: [live video catalog](https://gateway.askdodo.com/v1/api-models?type=video), [pricing assumptions](https://askdodo.com/askdodo-api/pricing/).

## Tool discovery and navigation

If Askdodo MCP is connected, inspect the runtime tool list and schemas; use only a tool that actually supports the selected operation. Do not guess tool names or assume a free catalog call authorizes generation. The REST examples above remain the fallback.

[askdodo-video-budget](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-budget) for complete project totals, [askdodo-video-generation](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-generation) for exact quotes and execution, and [askdodo-compare-prices](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-compare-prices) for cross-route comparisons. Navigate by installed skill name; no sibling installation is required.
