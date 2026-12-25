---
name: askdodo-chat
description: Build or adapt Askdodo text chat requests, streaming responses, function tools, and supported message inputs using an existing HTTP or OpenAI-compatible client.
---

# Askdodo chat

Implement the user's text workflow with their existing client. This is API integration guidance, not permission to answer ordinary chat by calling another model. Do not call inference merely to verify configuration; a chat POST can spend Credits.

## Select the contract

Read the [operation guide](https://askdodo.com/askdodo-api/overview/) and the public text catalog:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text'
```

Use the exact `id`. Verify `dodo.protocols` includes `chat_completions`, and inspect context/output limits, `tools`, `vision`, `structured_output`, privacy fields and price. A model's name is not a capability guarantee. `dodo.protocols` declares native upstream support. Ordinary Chat-capable models can also use Responses and Anthropic Messages via Gateway conversion; choose the client-facing format and supported feature subset separately. Translation-only native Responses is a distinct contract.

## Minimal Chat Completions request

Replace `YOUR_MODEL_ID` with the verified ID. The user sets the secret securely in a server environment. This example is a paid-capable request; run it only within the user's authorized execution scope.

```sh
curl --fail-with-body -sS --max-time 120 \
  'https://gateway.askdodo.com/api/v1/chat/completions' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{"model":"YOUR_MODEL_ID","messages":[{"role":"user","content":"Summarize the purpose of an API in one sentence."}],"max_tokens":128,"stream":false}
JSON
```

For an existing OpenAI Python client, configure `base_url="https://gateway.askdodo.com/api/v1"`, `api_key=os.environ["ASKDODO_API_KEY"]`, `max_retries=0` during a controlled trial, and a suitable timeout. Keep credentials out of browser bundles and output. Reuse dependencies already in the project.

Messages support the standard roles and text; image content uses `image_url` only with a vision-capable model. Chat `input_audio`, `file`, audio modalities and `web_search_options` are unsupported. Use the documented task endpoint for these requirements. `n` must be 1. Function tools require `type: "function"` and model support; the application executes functions and returns tool results. Gate external actions according to the user's authorization.

## Keep examples executable and request counts explicit

For Python/TypeScript implementations, use the bundled [complete client examples](references/clients.md). Provide the required imports (including Python `os` / `json` when used), client setup, exact model assignment, example tool implementation and argument validation. If a snippet intentionally omits setup, label it as illustrative rather than executable.

Only send a tool-result continuation after the first response actually contains validated `tool_calls` and the authorized application tool has returned its results. With no tool calls, return the first complete answer directly; do not send an unconditional second request. Preserve assistant tool-call IDs and reject unknown tools, malformed arguments and incomplete output. The streaming example is an alternative request mode, not a required third paid call after the tool example. Count and authorize each actual inference request.

## Streaming and completion

Set `stream: true`; add `--no-buffer` for curl. To request final usage, set `stream_options: {"include_usage": true}`. Parse SSE, ignore comment keepalives, and tolerate chunks with no choices. Handle error events after HTTP 200 as well as initial HTTP failures; partial output can be billable.

Only use model-supported parameter values. When both `max_tokens` and `max_completion_tokens` are present, the smaller governs output allowance subject to model/context limits; neither caps total charges. Reconcile input, output and cache costs with Usage. Do not replay timeouts or broken streams automatically; inspect Usage first. Retry 429/503 only when `Retry-After` is supplied and `x-should-retry` is not `false`.

Deliver the implementation or request, model/capability evidence and checks actually performed. Distinguish public discovery, local checks and paid execution.

## Complete SDK examples and tool lifecycle

Read [references/clients.md](references/clients.md) when implementing Python/TypeScript clients, tool-result round trips or streaming termination. It is bundled within this skill and needs no sibling installation. It includes a bounded local read-only tool example; user authorization still governs any replacement tool's external side effects.

For the Anthropic protocol use `POST https://gateway.askdodo.com/anthropic/v1/messages` with `anthropic-version: 2023-06-01`, the same Askdodo key and either a native Messages model or ordinary Chat-capable model using Gateway conversion. Keep Anthropic content/tool-result/event formats; do not paste Chat `tool` role messages into Messages. Web tools are covered by [**askdodo-web-search**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-web-search). Responses uses a distinct contract; use [**askdodo-responses**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-responses) and verify the route before adapting clients. Installing these skills does not itself configure Codex's backend.

Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) / [**askdodo-choose-model**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-choose-model) for current capability screening, [**askdodo-compare-prices**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-compare-prices) / [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) for token mix and settlement, and [**askdodo-troubleshooting**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-troubleshooting) for uncertain outcomes. If unavailable, the public text catalog, operation guide and bundled examples here provide the complete HTTP fallback. Preserve exact model ID, sanitized request ID, usage and finish reason; distinguish a completed answer, a tool handoff, truncation and a partial/error stream in the delivered integration.
