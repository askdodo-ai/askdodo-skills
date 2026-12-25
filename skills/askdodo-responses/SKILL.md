---
name: askdodo-responses
description: Integrate Askdodo Responses text, streaming, function tools and gateway web search through converted text routes, or the distinct native Seed Translation contract.
---

# Askdodo Responses

Use for `POST https://gateway.askdodo.com/api/v1/responses`. Distinguish the **client API surface** from **native upstream protocols**: public `dodo.protocols` describes native support. Ordinary models advertising `chat_completions` can also use Responses through Gateway conversion. A model need not list native `responses` to use this endpoint. The sole native Responses entry at the 2026-12-25 check, `seed-translation-u`, is a separate translation contract, not the full endpoint's capability ceiling.

```sh
# Public discovery, no key and no inference.
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text'
```

Choose an ordinary Chat-capable text route and check model-level tools, vision, context/output limits, privacy and price independently. Conversion adapts protocols; it does not add intelligence, guarantee tool/JSON correctness or reproduce every OpenAI feature. Installing these skills does not itself replace a coding tool's inference backend. A client such as Codex can use this Responses surface, but verify its required features against the supported subset below before changing its configuration.

## Ordinary text request

```sh
# Paid-capable; execute only within the user's inference authorization.
curl --fail-with-body -sS --max-time 120 \
  'https://gateway.askdodo.com/api/v1/responses' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  -H 'Content-Type: application/json' --data-binary @- <<'JSON'
{"model":"glm-5-3","instructions":"Answer concisely.","input":"Explain an API in one sentence.","max_output_tokens":128,"stream":false,"store":false}
JSON
```

Revalidate the example model first. Ordinary input can be a string or an array of message/tool-history items. Message roles include `system`, `developer`, `user`, `assistant`; content may be a string or text parts (`input_text` / `output_text`). User image parts use `input_image` with a data URL only on a vision-capable route; files/audio and `file_id` are unsupported. Do not infer image processing merely because a nonvision model accepts a history item.

| Parameter / feature | Ordinary converted Responses behavior |
| --- | --- |
| `model`, `input`, `instructions` | Exact model ID; input required; instructions become system guidance |
| `stream` | False by default; true emits Responses SSE events |
| `max_output_tokens` | Positive output allowance; check model/context limits; not a whole-request cost cap |
| `tools` | Flat Responses `function`, `custom`, function/custom `namespace`, or Gateway `web_search`; model tools capability still matters |
| `tool_choice` | `auto`, `none`, `required`, or named function/custom choice; model/provider may impose further limits |
| `parallel_tool_calls` | Forwarded into the converted tool request; handle every returned call ID |
| `temperature`, `top_p`, `reasoning.effort` | Model-dependent tuning; do not assume unsupported ranges work |
| `text.format` | Only `{"type":"text"}`; JSON-schema structured output is not supported on this converted surface |
| `store`, `background` | `true` rejected; no server-stored continuation or background execution |
| `previous_response_id` | Unsupported; resend the needed history explicitly |
| `truncation` | Only `disabled` supported |
| Unknown top-level fields / tools | 400 rather than silent acceptance |

`prompt_cache_key`, client metadata, metadata and service-tier hints are accepted but do not establish their upstream semantics. `text.verbosity`, reasoning summary/context hints and several web-search preferences are not enforceable controls here. Custom-tool grammar is guidance rather than a validated grammar constraint. Reasoning/encrypted history is not a stored reasoning-state guarantee. Use Chat and a suitably advertised model for model-supported structured JSON, then validate output yourself.

Python nonstreaming example (existing `openai` dependency):

```python
import os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
    base_url='https://gateway.askdodo.com/api/v1', max_retries=0, timeout=120)
result = client.responses.create(model='glm-5-3',
    input='Explain an API in one sentence.', max_output_tokens=128, store=False)
if result.status != 'completed':
    raise RuntimeError('Incomplete or failed response; inspect sanitized status and Usage')
answer = result.output_text
usage = result.usage
```

Inspect `output[]`, status, error, incomplete details and usage, not HTTP 200 alone. A completed function-call handoff is not a final natural-language answer. `output_text` is SDK convenience; direct JSON clients collect `output[].content[]` parts whose `type` is `output_text`.

## Streaming terminal states

Use `stream: true` with curl `--no-buffer` or SDK streaming. Ignore SSE comment keepalives; collect `response.output_text.delta`, and handle `response.completed`, `response.incomplete` and `response.failed`. EOF without a terminal event is uncertain, not success. HTTP failures before streaming and errors after HTTP 200 are separate paths. Partial usage may be billed.

```python
stream = client.responses.create(model='glm-5-3',
    input='Explain an API in one sentence.', max_output_tokens=128,
    store=False, stream=True)
parts, terminal, observed = [], None, None
try:
    for event in stream:
        if event.type == 'response.output_text.delta':
            parts.append(event.delta)
        elif event.type in ('response.completed', 'response.incomplete', 'response.failed'):
            terminal, observed = event.type, event.response
        elif event.type == 'error':
            raise RuntimeError('Stream error; inspect Usage before replay')
finally:
    stream.close()
if terminal != 'response.completed':
    raise RuntimeError('Incomplete stream; preserve partial output and inspect Usage')
answer, usage = ''.join(parts), observed.usage
```

The final response includes usage where available; missing usage is unknown, not free. An output-token limit can produce `status: incomplete` with `incomplete_details.reason: max_output_tokens`. Do not automatically regenerate a truncated or disconnected response.

## Function tools and explicit history

A Responses function declaration is flat, unlike Chat's nested `function` object:

```json
{"type":"function","name":"lookup_policy","description":"Read a local policy.","parameters":{"type":"object","properties":{"name":{"type":"string","enum":["returns"]}},"required":["name"],"additionalProperties":false}}
```

When `output[]` contains `function_call`, validate its `name`, parse/validate `arguments` and gate the application's action under the user's authorization. Preserve `call_id`. For a second request resend the original message(s), returned call item(s), and a matching result for every call:

```json
{"model":"glm-5-3","input":[{"role":"user","content":"Look up the returns policy."},{"type":"function_call","call_id":"RETURNED_CALL_ID","name":"lookup_policy","arguments":"{\"name\":\"returns\"}"},{"type":"function_call_output","call_id":"RETURNED_CALL_ID","output":"{\"window_days\":30}"}],"max_output_tokens":256,"store":false}
```

Use the actual returned IDs/arguments, never fabricate a tool result in execution. Bound tool rounds and handle unknown names, invalid JSON, partial streams and failed tools. Functions/custom tools run in the application; Gateway `web_search` is executed server-side. Custom tool calls/results use their corresponding `custom_tool_call` / `custom_tool_call_output` shapes.

## Gateway search

For ordinary tool-capable text routes add `tools: [{"type":"web_search"}]`; optionally request `include: ["web_search_call.action.sources"]`. Gateway search can fetch pages by default; `external_web_access: false` narrows this to search only, not a promise of a cache-only/offline search. This is distinct from the translation route, which rejects tools. Confidential/TEE routes reject network tools: select an eligible route or provide user-supplied content instead of silently weakening privacy. See [**askdodo-web-search**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-web-search) for a full request and limitations.

## Native translation, billing and recovery

For `seed-translation-u`, read [references/translation.md](references/translation.md): user/input_text translation options, no tools, no streaming, no general agent semantics. Those limits do not constrain ordinary converted text Responses.

Rates follow the exact selected model's input/output/cache pricing; conversion and web/tool rounds can add billable tokens. Route privacy flags do not cover search-provider retention; `store: false` is not zero retention. Text calls are not deduplicated: inspect Usage after timeout/disconnect or `x-should-retry: false` before resending. Fix 400 using `error.param`; refresh the exact model for 404; resolve 401/402/403 through authorized account controls.

Use [**askdodo-text-routing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-text-routing) with `--allow-conversion` for API-surface screening, [**askdodo-chat**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-chat), [**askdodo-billing**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-billing) or [**askdodo-troubleshooting**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-troubleshooting) when installed. If absent, this skill's bundled reference, [public catalog](https://gateway.askdodo.com/v1/api-models?type=text) and [operation guide](https://askdodo.com/askdodo-api/overview/) provide the REST fallback. Report the client API, native/converted mode, exact route, verified capabilities, cost assumptions and actual checks separately.
