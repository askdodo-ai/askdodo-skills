---
name: askdodo-overview
description: Explain how to connect to Askdodo APIs, discover endpoints, and plan a first integration when the user has not chosen a specific workflow.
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

Use the OpenAI-compatible base `https://gateway.askdodo.com/api/v1`; append an operation such as `/chat/completions` or `/responses` once. The Anthropic base is `https://gateway.askdodo.com/anthropic`, with Messages at `/anthropic/v1/messages`. Do not append `/api/v1` twice or assume every text model supports every protocol.

For images use `/images/generations` or `/images/edits`; video uses `/video/queue` and `/video/retrieve`. Audio, embeddings and decisions have separate payloads: consult the operation guide rather than converting Chat messages mechanically.

## Return a usable connection plan

Give the exact host, operation, model ID, required environment variable and a minimal request in the user's language. For direct HTTP use `Authorization: Bearer $ASKDODO_API_KEY`; existing OpenAI SDKs accept the raw environment key with a configurable base URL. Keep keys server-side and never request their value in chat, logs or committed files.

State which steps are public reads and which can spend Credits. Review current model rates and key spending controls before any authorized inference; an output-token limit does not cap total cost. For uncertain outcomes, inspect Usage and existing job IDs before resubmitting. Report whether checks were public-only or authenticated, and leave unavailable checks explicit.
