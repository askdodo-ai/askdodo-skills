---
name: askdodo-overview
description: Plan a first Askdodo API integration with endpoint discovery and workflow selection.
---

# Askdodo API orientation

Use this for first-connection questions and integration planning. If the user already specifies chat, migration, media generation, pricing or privacy, address that task directly rather than giving a general tour. This skill works independently with HTTP; no Askdodo SDK or MCP server is required.

## Establish the task

Identify the intended output, existing client, deployment environment and whether the user wants explanation, code changes or execution. Preserve their chosen provider and workflow. A request to explain or configure an API is not authorization to submit paid inference, upload files, change account limits or replace an existing integration.

## Discover before configuring

Read the [current operation guide](https://askdodo.com/askdodo-api/overview/) and retrieve public metadata without a key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/models?type=all'
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=all'
```

The SDK model list is for discovery; the richer catalog includes capabilities and prices. Select an exact `data[].id` and inspect its operation and protocol. Omitted `type` returns text models. Record the retrieval date; a failed lookup leaves availability unverified. Discovery does not validate credentials, account access, balance or output quality.

Use the OpenAI-compatible base `https://gateway.askdodo.com/api/v1`; append an operation such as `/chat/completions` or `/responses` once. The Anthropic base is `https://gateway.askdodo.com/anthropic`, with Messages at `/anthropic/v1/messages`. Do not append `/api/v1` twice. `dodo.protocols` lists native upstream protocols: ordinary Chat-capable text models also work through Responses and Messages via Gateway conversion. Check the client-facing API subset and model capability separately; translation has its own native Responses contract.

For images use `POST /images/generations` or `POST /images/edits`; video uses `POST /video/queue` and `POST /video/retrieve`. Audio, embeddings and decisions have separate payloads: consult the operation guide rather than converting Chat messages mechanically.

## Return a usable connection plan

Give the exact host, operation, model ID, required environment variable and a minimal request in the user's language. For direct HTTP use `Authorization: Bearer $ASKDODO_API_KEY`; existing OpenAI SDKs accept the raw environment key with a configurable base URL. Keep keys server-side and never request their value in chat, logs or committed files.

State which steps are public reads and which can spend Credits. Review current model rates and key spending controls before any authorized inference; an output-token limit does not cap total cost. For uncertain outcomes, inspect Usage and existing job IDs before resubmitting. Report whether checks were public-only or authenticated, and leave unavailable checks explicit.

## Endpoint and workflow map

OpenAI-compatible operation paths below are relative to `https://gateway.askdodo.com/api/v1`. The catalog's `dodo.protocols` describes **native** protocols, not the complete Gateway compatibility surface. Ordinary Chat-capable text models can use `/responses` and Messages through conversion, including supported tool/SSE workflows. `seed-translation-u` is the separate native translation-only Responses route. Conversion supports a documented subset, not every OpenAI/Anthropic feature. Installing a skill and replacing a coding tool's inference backend remain separate actions.

| Intent | Endpoint | Skill by name |
| --- | --- | --- |
| Authentication and key lifecycle | Headers; signed-in `/askdodo-api/keys/` UI | [**askdodo-auth**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-auth), [**askdodo-api-keys**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-api-keys) |
| Discovery / shortlist / ranking | Public `/models`; rich `/v1/api-models` at host root | [**askdodo-models**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-models), [**askdodo-choose-model**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-choose-model), [**askdodo-text-routing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-text-routing) |
| Chat, function tools, SSE | `POST /chat/completions` | [**askdodo-chat**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-chat) |
| Text, tools, streaming / separate native translation | `POST /responses`; ordinary text converts, translation uses its own contract | [**askdodo-responses**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-responses) |
| Web search / page fetch | `POST /responses` with `web_search`, or Messages web tools | [**askdodo-web-search**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-web-search) |
| Retrieval vectors | `POST /embeddings`, `POST /embeddings/multimodal` | [**askdodo-embeddings**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-embeddings) |
| Typed classification | `POST /systemone` | [**askdodo-decisions**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-decisions) |
| Image generation / editing | `POST /images/generations`, `POST /images/edits`; `GET /images/{job_id}` | [**askdodo-image-generation**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-image-generation), [**askdodo-image-editing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-image-editing) |
| Video estimate / generation | `POST /video/quote`, `POST /video/queue`, `POST /video/retrieve` | [**askdodo-video-cost**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost), [**askdodo-video-generation**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-generation) |
| Speech / transcription / sound | `POST /audio/speech`, `POST /audio/transcriptions`, `POST /audio/generations` | [**askdodo-audio**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio) |
| Estimate / reconciliation | Public rates; authenticated `GET /billing/balance`, `GET /billing/usage`, `GET /billing/usage/{request_id}`, `GET /billing/usage/summary` | [**askdodo-compare-prices**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-compare-prices), [**askdodo-billing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) |
| Privacy / recovery | Exact-route metadata; existing IDs and Usage | [**askdodo-privacy**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-privacy), [**askdodo-troubleshooting**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-troubleshooting) |

For video polling, retain the returned `model` and `queue_id`, then send them as JSON to `POST /video/retrieve`: `{"model":"<returned model>","queue_id":"<returned queue_id>"}`. There is no `GET /video/retrieve` polling operation; use the same authorized API key and inspect the returned status before retrieving the result.

These are optional navigation targets by skill name; no sibling files are required. If absent, follow this skill's public operation guide and category catalog with direct HTTP. For optional OAuth MCP discovery use [**askdodo-mcp**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-mcp) when installed; REST remains usable without it. Do not assume MCP availability authorizes a paid tool call or replace the user's chosen client.

A useful handoff contains the intended output, source/fetch date, exact model and operation/configuration, capability/privacy evidence, cost assumptions, authorized actions and existing private job/request IDs. An account read needs access authorization; a public catalog lookup does not need a key. Keep secrets and private inputs out of shared handoffs.
