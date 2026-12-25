---
name: askdodo-text-routing
description: Filter and rank current Askdodo text routes by protocol, capabilities, privacy, context and workload cost; produce a structured capability matrix and explicit rejection reasons without inference.
---

# Route a concrete text workload

Use for “which route fits this task/budget?” rather than a universal quality ranking. Establish required client API surface versus native upstream protocol, tools/vision/structured output, privacy requirement, per-request input/output allowance, request count and maximum budget. Include reasoning/protocol overhead in planning; the catalog is not an evaluation benchmark. Do not relax a requirement silently to get matches.

## Live selection and reusable evidence

This skill is independently installable: Python 3 standard library only, no key, no inference, no sibling imports. Run from this skill directory:

```sh
python3 scripts/route_text.py --protocol chat_completions --tools --private \
  --input-tokens 4000 --output-tokens 1000 --requests 100 --budget-usd 5 --limit 5
python3 scripts/route_text.py --protocol responses --allow-conversion --tools --input-tokens 1000 --output-tokens 256
python3 scripts/route_text.py --protocol responses --allow-conversion --web-search --limit 5
python3 scripts/route_text.py --matrix
python3 scripts/route_text.py --matrix --snapshot /YOUR/CHOSEN/PATH/text-catalog.json
python3 scripts/route_text.py --catalog-file /YOUR/CHOSEN/PATH/text-catalog.json \
  --protocol messages --tools --input-tokens 1000 --output-tokens 256
```

`--snapshot` writes the fetched catalog and timestamp only to an explicitly supplied **new** path, refusing to overwrite any existing file; keep research snapshots outside the repository unless requested. `--catalog-file` accepts that envelope or a raw catalog, labels the result offline and never calls it current. A raw catalog without a timestamp has unknown age. Refresh before a paid decision; a historical snapshot cannot prove current availability or pricing. `--matrix` includes every row's capability evidence; ordinary output includes eligible candidates, rejection reasons and uncertain prices. Exit 0 means matches (or successful matrix inspection), 2 no eligible matches, 1 fetch/schema failure. A native-mode no-match is not evidence against converted endpoint availability; retry discovery with `--allow-conversion` when that matches the user's intended API surface. Failed live fetches do not silently use an old file.

## Decision order

1. Distinguish native upstream protocol from Gateway API surface. By default `--protocol` requires exact `dodo.protocols` membership, preserving the existing native filter. With `--allow-conversion`, ordinary Chat-capable routes also qualify for Responses and Messages. Every result reports `native_protocols`, derived `api_surfaces`, `protocol_match` and predicted `route_mode` (`native` or `converted`). Gateway-executed Messages web tools use conversion even on a native Messages model; the protocol match stays native while the predicted route mode is converted. This is documented-path screening, not execution tracing. A missing native declaration does not mean the converted API is unavailable. `seed-translation-u` remains a separate native translation contract, not a general agent route.
2. Exclude missing/false required capability fields. `--private` requires explicit `zero_data_retention: true`; `--tee` requires explicit `tee: true`; pass both `--private --tee` when both claims are required, neither flag is attestation/E2EE verification.
3. Require published context to cover input + output and output ceiling to cover the allowance. This is a capacity screen, not exact tokenization or quality proof.
4. Compute a comparable uncached base-rate workload using Decimal and exact units. Unknown, time-dependent and possibly long-context prices remain unpriced. If a budget is required, unknown cost cannot pass it.
5. Rank eligible known estimates by total USD, then exact ID; keep unknown estimates last. Return rejection reasons and disclose exclusions. A cheaper candidate does not imply equivalent performance.

## Capability matrix meaning

The structured matrix includes exact ID, native protocols, derived API surfaces, requested native/converted route mode, contract, context/output limits, tools, vision, structured output, retention, TEE, rate version and catalog revision. Null means unknown. Treat `structured_output: false` as no advertised guarantee even if the endpoint forwards `response_format`; validate returned JSON yourself. Do not equate uncensored metadata with privacy. An empty match is useful evidence: report which constraints ruled candidates out and ask which tradeoff the user accepts.

At the 2026-12-25 check, the text catalog exposed 100 rows: 99 native Chat, 11 native Messages and 1 native Responses (overlapping counts). Ordinary Chat routes can also use Gateway-converted Responses/Messages; native counts do not measure API-surface availability. This is historical orientation, not a maintained availability promise. Use `--matrix --allow-conversion --protocol responses` to see each route's mode. The native translation route's tool/stream restrictions do not apply to converted ordinary text.

`--web-search` requires Responses or Messages, `tools: true` and explicitly non-TEE metadata; confidential/TEE routes reject Gateway network tools. Use `--allow-conversion` to include ordinary Chat-native routes for either surface. Missing/unknown privacy metadata is not permission to weaken the user's requirements. This flag screens compatibility and adds no paid execution. A simple token estimate excludes the extra search/model rounds. `--structured-output --protocol responses` returns no eligible matches because this Responses surface supports text format only, even if an underlying model advertises structured output on another surface. Function/custom-tool schema validation and custom grammar guarantees are separate from that flag.

Prices use microUSD per 1M tokens: `(input_rate * input_tokens + output_rate * output_tokens) * requests / 10^12` yields USD; multiply by 100 for Credits. Estimates exclude cache mixes, tools/search rounds, retries, context/time tiers and settlement rounding. Missing rate is not zero. Budget results are conditional estimates, not spending caps; an actual account/key limit is separate.

Deliver the constraints, shortlisted exact IDs, price assumptions and fetch time, capability gaps, ranking rule and whether any inference actually ran. Carry this evidence into [**askdodo-chat**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-chat), [**askdodo-web-search**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-web-search), [**askdodo-responses**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-responses), [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) or [**askdodo-privacy**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) by skill name. If unavailable, use the [public text catalog](https://gateway.askdodo.com/v1/api-models?type=text) and [operation guide](https://askdodo.com/askdodo-api/overview/) directly. Existing [**askdodo-choose-model**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-choose-model) and [**askdodo-compare-prices**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-compare-prices) remain useful focused tools; their installation is not required here.
