---
name: askdodo-compare-prices
description: Estimate and compare Askdodo text, image, video and audio API workload costs using exact model IDs and matching published units. Use for API budgets, route comparisons or provider cost comparisons.
---

Use a concrete workload: exact model IDs, uncached input tokens, billed output tokens per request, request count, and protocol. Billed output should include reasoning tokens when applicable. Keep different hosting, privacy and capability routes distinct when comparing.

Run from this skill directory with Python 3:

```sh
python3 scripts/compare_prices.py --model glm-5-3 --model glm-5-3-tee-p --input-tokens 1000 --output-tokens 1000 --requests 100
```

`--model` may be repeated. `--protocol` defaults to `chat_completions` and screens native catalog declarations. It does not enumerate all Gateway-converted Responses/Messages routes; a protocol rejection is not proof that the API surface is unavailable. Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) with `--allow-conversion` to screen those surfaces, preserving the model's same token rates and the extra round/feature caveats. The helper reads public data without a key or generation, validates exact IDs, native protocol, published context/output limits and units, and uses Decimal arithmetic. `microUSD/1M_tokens` rates require division by 10^12 when multiplied by token counts to obtain USD. One Account Credit equals USD 0.01. Zero token counts are allowed; requests must be positive integers. Negative or fractional counts are rejected.

The result is an uncached standard-time base-rate estimate before settlement rounding, not a final charge. Cache reads/writes, long-context or time tiers, tools, search and retries need their matching pricing conditions; do not silently apply this estimate to those cases. Time-dependent routes and workloads at or above a published long-context threshold are conservatively left unpriced for the matching official pricing workflow. Missing rates remain unpriced, even if a workload quantity is zero. Exit 2 means at least one requested route could not be priced; report its reason and do not produce a complete aggregate. Exit 1 means fetching or schema validation failed. A lower estimate does not establish equivalent output quality or privacy.

Return the token mix, exact IDs, rate version/effective date, fetch time, USD and Credits, and relevant exclusions. Each priced row includes `usd_per_million_input_tokens`, `usd_per_million_output_tokens`, `context_window_tokens` and `max_output_tokens`, so rates and limits can be reviewed from the same fetched catalog. Token limits are full decimal integer counts, not K/M abbreviations. Never multiply a video tier by seconds or add incompatible token/output unit prices directly.

Sources: [pricing and billing assumptions](https://askdodo.com/askdodo-api/pricing/), [live text catalog](https://gateway.askdodo.com/v1/api-models?type=text), [Private route comparisons](https://askdodo.com/private-ai-api/).

For media budgets, the helper above covers text only. Fetch the category's public `/v1/api-models?type=image`, `?type=video` or `?type=audio` catalog, and compare the same task configuration:

- Images: match ID, capability/input kind, size, input/output counts and parameters. Inspect `pricing.billing`, `pricing.unit`, `pricing.price_microusd` and any extra-input rates; do not assume an editing/reference job has the text-to-image base rate.
- Video: match ID, capability/input kind, resolution, duration, aspect ratio, audio and references. Use the exact `durations[].price_microusd` for that duration when the matching parameters are established; never interpolate. Missing or nondefault parameter pricing needs the official quote workflow.
- Audio: match capability, format, voice and applicable controls. Inspect `pricing.unit`, `pricing.billing` and `pricing.billing_rule` (step, step unit, rounding and minimum steps). Normalize only after applying its published rule; characters, seconds and output tokens are different units. Missing rules require clarification rather than a guessed total.

Read the matching [image pricing](https://askdodo.com/askdodo-api/models/image/), [video pricing](https://askdodo.com/askdodo-api/models/video/) or [audio pricing](https://askdodo.com/askdodo-api/models/audio/) conditions. Convert a confirmed microUSD task subtotal to USD, then add task subtotals. For cross-provider comparisons, retain each provider's source/check date, exact version, currency, billing units, rounding/minimums and task conditions; separate subscriptions or included allowances from usage rates. Mark unknown costs instead of treating them as zero.

## Worked cross-provider comparison

The following is a **dated public-catalog calculation**, checked 2026-12-25, not an inference trial, quality benchmark or claim of current availability. The two comparison groups use the same workload: Chat-compatible text, 100 requests × 1000 uncached input + 500 billed output tokens, no tools/search, no cache, no retries, no long-context tier. Both providers' exact route capability and data-policy conditions still require verification before use.

Sources: [Askdodo live text catalog](https://gateway.askdodo.com/v1/api-models?type=text), [OpenRouter live models](https://openrouter.ai/api/v1/models), [OpenRouter pricing schema](https://openrouter.ai/docs/api-reference/models/get-models). Askdodo rates are microUSD per million tokens; OpenRouter `pricing.prompt` / `completion` are USD per token. Normalize to USD per million tokens before comparing.

| Group / exact route | Input USD/1M | Output USD/1M | Workload USD | Published privacy evidence |
| --- | ---: | ---: | ---: | --- |
| Standard: Askdodo `glm-5-3` | 0.084458 | 1.5972 | 0.0883058 | `zero_data_retention: false`, `tee: false` |
| Standard: OpenRouter `z-ai/glm-5.3` | 0.45 | 2 | 0.145 | Model-list pricing does not establish provider-specific retention; inspect the actual provider route |
| TEE-labeled: Askdodo `glm-5-3-tee-p` | 1.61 | 5.06 | 0.414 | `zero_data_retention: true`, `tee: true`; published claims only |
| TEE-labeled: OpenRouter `z-ai/glm-5.3:tee` | 1.8 | 5.75 | 0.4675 | `:tee` ID is not by itself proof of zero retention, client encryption or request-specific attestation |

Reproduce the calculation without credentials or inference:

```python
from decimal import Decimal
rates_usd_per_million = {
    'askdodo/glm-5-3': ('0.084458', '1.5972'),
    'openrouter/z-ai/glm-5.3': ('0.45', '2'),
    'askdodo/glm-5-3-tee-p': ('1.61', '5.06'),
    'openrouter/z-ai/glm-5.3:tee': ('1.8', '5.75'),
}
for route, (inp, out) in rates_usd_per_million.items():
    usd = (1000 * Decimal(inp) + 500 * Decimal(out)) * 100 / Decimal(1_000_000)
    print(route, 'USD', usd)
```

Refresh both source rows, exact IDs, check dates and privacy conditions before a recommendation. OpenRouter's aggregate model price can differ from a pinned provider endpoint; inspect [GLM 5.3 provider endpoints](https://openrouter.ai/api/v1/models/z-ai/glm-5.3/endpoints) and preserve the provider/routing conditions in a final comparison. The examples do not claim identical quantization, provider, output quality, limits or privacy. A required privacy condition disqualifies an unknown/unsuitable route even if its arithmetic is cheaper. Do not compare a standard route with a Private/TEE route as though the conditions were interchangeable.

Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) for combined capability screening and estimated-cost ranking, [**askdodo-privacy**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) for claim boundaries and [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) for settlement. If absent, the public sources and arithmetic above are sufficient. None of these estimates locks price or raises a spending limit.
