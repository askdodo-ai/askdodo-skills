---
name: askdodo-choose-model
description: Choose current Askdodo text, image, video or audio API routes by operation, inputs, capabilities, privacy and budget. Use when selecting exact compatible model IDs before integration.
---

Choose an exact Developer API route from the current public catalog, distinguishing native upstream protocol from the user's required client API surface. Do not infer support from a model family, ID suffix, or a workspace model list.

Run the self-contained Python 3 helper from this skill directory:

```sh
python3 scripts/choose_model.py --protocol chat_completions --private --tools --input-tokens 1000 --output-tokens 1000
python3 scripts/choose_model.py --protocol messages --vision
```

This existing helper's `--protocol` remains a **native-protocol** filter for compatibility; no match does not mean a converted Gateway API is unavailable. Ordinary Chat-capable models can also use Responses and Messages through conversion. For API-surface screening use `route_text.py --allow-conversion` in the independently installable [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) skill. Optional filters include `--tee` and `--structured-output`. Input and output token counts are per request; the helper checks their sum against published context and output against the published output ceiling. Reasoning and protocol overhead can consume additional capacity. Missing required fields exclude a candidate. Exit 2 means no match; exit 1 means fetching or schema validation failed.

The default output displays at most 10 matches; `--limit` changes the display limit and `count` reports all matches.

Return a shortlist with exact IDs, protocol, relevant limits and current evidence. Listed support is not a quality benchmark or confirmation that the user's key can use a route. If quality matters, explain the task-specific tradeoff; do not claim a universal best model. No paid request is needed for discovery.

Developer text fields are under `dodo`: `protocols`, `context_window`, `max_output_tokens`, `tools`, `vision`, `structured_output`, `zero_data_retention`, and `tee`. Explicit `true` is required for enabled filters. TEE support is not request-specific attestation or proof of E2EE.

Sources: [current catalog](https://gateway.askdodo.com/v1/api-models?type=text), [Private route guide](https://askdodo.com/private-ai-api/), [privacy boundaries](https://askdodo.com/privacy/). Recheck live data before relying on availability.

For image, video or audio selection, fetch the matching public catalog with `?type=image`, `?type=video` or `?type=audio` at the same `/v1/api-models` endpoint. The helper above only filters text. Match exact ID **and** capability/input kind, then inspect required inputs, supported parameters and limits; an ID can have multiple rows. Image rows distinguish size, input image count, output count and per-image pricing. Video rows distinguish resolution and published duration tiers. Audio rows distinguish capability (for example TTS), voices/formats, input limits, controls and billing units. Use explicit current privacy fields for that category; do not copy text `dodo` field paths onto media. Unknown support stays unknown. Ask for the missing operation or constraint when it changes which route works.

Use [image models/prices](https://askdodo.com/askdodo-api/models/image/), [video models/prices](https://askdodo.com/askdodo-api/models/video/) and [audio models/prices](https://askdodo.com/askdodo-api/models/audio/) for matching conditions. For comparisons with another supplier, record its exact model/version, operation, capabilities, limits, privacy scope, pricing source and check date. Similar names do not establish equivalent routes.

## Match, rank and hand off

Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) for a single independently installable filter-plus-price ranking and structured capability matrix. This existing helper intentionally preserves its focused filter CLI: it does not rank price or quality. Prefer hard constraints first (protocol, required inputs/tools/privacy, context/output), then estimate the same token mix or exact media configuration. Show 2–3 viable routes and the tradeoff, including explicit reasons rejected routes fail. “No match” is not permission to lower privacy or omit tools.

For embeddings and decisions inspect the matching `type=embedding` or `type=decision` catalog, `operations`, context, dimensions/question types and token prices; use [**askdodo-embeddings**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-embeddings) / [**askdodo-decisions**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-decisions) when present. Responses has two distinct paths: ordinary Chat-capable text uses Gateway conversion with supported tools/SSE, while the native translation-only route retains its constrained contract. Conversion does not promise every OpenAI feature; for example converted Responses supports text output rather than JSON-schema formatting. Use [**askdodo-responses**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-responses) for its limits.

Carry the selected ID, operation/protocol, required capability evidence, limits, retrieval time and pricing assumptions into [**askdodo-chat**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-chat) or the matching media skill, then [**askdodo-compare-prices**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-compare-prices) / [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) before execution. [**askdodo-privacy**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) explains retention/TEE boundaries. If no related skill is installed, the public catalog and official references above are the complete REST fallback; never import sibling scripts.
