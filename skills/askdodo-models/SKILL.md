---
name: askdodo-models
description: Inspect the Askdodo public model catalog for exact IDs, capabilities and configurations.
---

# Inspect the Askdodo catalog

Use for model lists, capability questions and availability checks. Fetch public metadata without an API key; discovery does not generate output, establish account access or benchmark quality.

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/models?type=all'
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text'
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=all'
```

The SDK-compatible `/api/v1/models` returns a `data` array. The rich `/v1/api-models` catalog adds operations, capabilities, limits and prices. Omitted `type` selects text. Use the published categories `text`, `image`, `video`, `audio`, `embedding`, `decision` or `all`. Translation appears under top-level `type: translation` in `all`, with top-level `protocols`/`pricing`; the text view exposes its protocol/capabilities under `dodo`. Do not discard translation while filtering the `all` view for `type: text`. Record source URL, fetch time and revision where provided.

## Interpret each schema, not just the ID

For text, **native protocol** and **client API surface** are separate dimensions. A `chat_completions` route also works through Gateway-converted Responses and Messages. A native Messages route need not use the same internal path as converted Messages, and web tools are Gateway executed. The native Responses-only translation route retains its own restricted contract; do not apply its no-tools/no-streaming constraints to ordinary converted text. Check the endpoint subset as well as model tools/vision/privacy/limits. A native-protocol filter returning no matches does not establish that a converted API is unavailable.


| Category | Capability/limit fields | Price fields and grouping |
| --- | --- | --- |
| Text | native `dodo.protocols`, `context_window`, `max_output_tokens`, `tools`, `vision`, `structured_output`, `thinking_levels` | `dodo.price`; preserve revision, price version and effective date |
| Image | `capability`, `input_kind`, `input_limits`, `size`, input/output counts, `parameters` | Exact ID + operation + size + inputs; `pricing` and extra-input fees |
| Video | `capability`, `input_kind`, `input_limits`, resolution, durations and parameters | Exact configuration + `durations[]`; do not multiply or interpolate tiers |
| Audio | `capability`, formats/voices/controls, input limits | `pricing.billing`, `unit`, `billing_rule`; characters and seconds differ |
| Embedding | `operations`, `input_modalities`, `context_length`, dimensions, encodings | `pricing` text/image input rates in microUSD per million tokens |
| Decision | `operations`, `question_types`, `context_length`, `streaming` | Separate input/output token rates in `pricing` |

Repeated media IDs are configurations, not separate model counts. Report both unique IDs and row counts when useful. Text metadata uses `dodo`; copying those paths onto media loses evidence. Missing values mean unknown, not false, free or supported. Privacy fields describe published claims, not request-specific verification.

Read-only Python inspection:

```python
import json
from urllib.request import Request, urlopen
url = 'https://gateway.askdodo.com/v1/api-models?type=text'
request = Request(url, headers={'User-Agent': 'Askdodo-Skills/1.0',
                                'Accept': 'application/json'})
with urlopen(request, timeout=30) as response:
    rows = json.load(response)['data']
for row in rows:
    d = row.get('dodo', {})
    print(row['id'], d.get('protocols'), d.get('tools'),
          d.get('structured_output'), d.get('price', {}).get('unit'))
```

For a ready capability matrix and cost-ranked matches use [**askdodo-text-routing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-text-routing). For selection and pricing use [**askdodo-choose-model**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-choose-model) / [**askdodo-compare-prices**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-compare-prices). If absent, filter the public data above and use the [current model directory](https://askdodo.com/askdodo-api/models/text/) plus [operation guide](https://askdodo.com/askdodo-api/overview/). A failed fetch leaves availability unverified: retain a dated snapshot only as historical evidence, never silently claim it is live.
