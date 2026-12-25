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

Use the exact `id`. Verify `dodo.protocols` includes `chat_completions`, and inspect context/output limits, `tools`, `vision`, `structured_output`, privacy fields and price. A model's name is not a capability guarantee. If the user needs Responses or Anthropic Messages, confirm that protocol separately and follow its request format.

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

## Streaming and completion

Set `stream: true`; add `--no-buffer` for curl. To request final usage, set `stream_options: {"include_usage": true}`. Parse SSE, ignore comment keepalives, and tolerate chunks with no choices. Handle error events after HTTP 200 as well as initial HTTP failures; partial output can be billable.

Only use model-supported parameter values. When both `max_tokens` and `max_completion_tokens` are present, the smaller governs output allowance subject to model/context limits; neither caps total charges. Reconcile input, output and cache costs with Usage. Do not replay timeouts or broken streams automatically; inspect Usage first. Retry 429/503 only when `Retry-After` is supplied and `x-should-retry` is not `false`.

Deliver the implementation or request, model/capability evidence and checks actually performed. Distinguish public discovery, local checks and paid execution.
