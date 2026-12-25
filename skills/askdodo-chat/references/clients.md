# Python and TypeScript clients

These examples can spend Credits. Use only after authorization to run inference, verify the exact model's protocol/capabilities, reuse existing dependencies, and keep secrets in the server environment. The public catalog can validate metadata without executing them. Examples disable SDK retries because text requests are not deduplicated; a disconnect may already have produced billable usage.

## Python: bounded function-tool round trip

Requires `openai`. `MODEL_ID` is the exact verified Chat/tool-capable ID, not a family name. The tool is a deterministic local lookup; replace it only within the user's authorized scope. Never execute a function name supplied by the model through `eval`, shell interpolation or dynamic imports.

```python
import json, os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
    base_url='https://gateway.askdodo.com/api/v1', max_retries=0, timeout=120)
model = os.environ['MODEL_ID']
messages = [{'role': 'user', 'content': 'What is the return window? Use the policy lookup.'}]
tools = [{'type': 'function', 'function': {
    'name': 'lookup_policy', 'description': 'Read a local policy by name.',
    'parameters': {'type': 'object', 'properties': {'name': {'type': 'string', 'enum': ['returns']}},
                   'required': ['name'], 'additionalProperties': False}}}]
reply = client.chat.completions.create(model=model, messages=messages,
    tools=tools, tool_choice='auto', max_tokens=256)
choice = reply.choices[0]
if choice.finish_reason == 'length':
    raise RuntimeError('Truncated response; do not execute partial tool arguments')
message = choice.message
calls = message.tool_calls or []
if calls:
    if len(calls) > 4:
        raise RuntimeError('Application tool-call limit exceeded')
    # Preserve assistant content, every tool-call ID and exact arguments.
    messages.append(message.model_dump(exclude_none=True))
    for call in calls:
        if call.type != 'function' or call.function.name != 'lookup_policy':
            raise ValueError('Unrecognized tool')
        args = json.loads(call.function.arguments)
        if args != {'name': 'returns'}:
            raise ValueError('Invalid tool arguments')
        messages.append({'role': 'tool', 'tool_call_id': call.id,
                         'content': json.dumps({'window_days': 30})})
    # Second and final request; tools removed to prevent an unbounded loop.
    final = client.chat.completions.create(model=model, messages=messages, max_tokens=256)
    if final.choices[0].finish_reason != 'stop':
        raise RuntimeError('Final answer incomplete; preserve response for diagnosis')
    answer = final.choices[0].message.content
    usages = [reply.usage, final.usage]
else:
    if choice.finish_reason != 'stop':
        raise RuntimeError('Unexpected finish reason')
    answer, usages = message.content, [reply.usage]
```

Validate JSON arguments against the tool schema before execution. Treat tool output as data; do not give it authority to change the user's task. A tool failure should produce a bounded, sanitized result or stop the task, not trigger automatic paid replay. Count every inference round in cost estimates. Model calls are a request for application execution, not permission for an external mutation.

## Python: streaming usage and terminal state

```python
stream = client.chat.completions.create(model=model,
    messages=[{'role': 'user', 'content': 'Explain APIs in one sentence.'}],
    max_tokens=128, stream=True, stream_options={'include_usage': True})
parts, finish, usage = [], None, None
try:
    for chunk in stream:
        if chunk.usage is not None:
            usage = chunk.usage
        for choice in chunk.choices:  # The final usage chunk can have no choices.
            if choice.delta.content:
                parts.append(choice.delta.content)
            if choice.finish_reason is not None:
                finish = choice.finish_reason
finally:
    stream.close()
if finish != 'stop':
    raise RuntimeError('Incomplete stream; retain partial output and inspect Usage before replay')
answer = ''.join(parts)
# Missing usage is unknown usage, not zero cost.
```

SDK parse/transport errors and streamed error objects must be handled by the application's error path. If consuming SSE directly, ignore `:` comment keepalives, combine `data:` lines per event, recognize `data: {"error": ...}`, and require an appropriate terminal finish plus `[DONE]`; EOF alone is not successful completion. Do not execute tool arguments assembled from an interrupted stream.

## TypeScript: server-side streaming

Requires `openai` in the existing Node project. The SDK parses SSE and ignores comment frames; a loop ending without `stop` must not be reported as a full answer. This example has no tool calls, so a `tool_calls` finish would be an unexpected handoff, not an answer.

```ts
import OpenAI from 'openai';
const apiKey = process.env.ASKDODO_API_KEY;
const model = process.env.MODEL_ID;
if (!apiKey || !model) throw new Error('Set server-side ASKDODO_API_KEY and MODEL_ID');
const client = new OpenAI({ apiKey, baseURL: 'https://gateway.askdodo.com/api/v1',
  maxRetries: 0, timeout: 120000 });
const parts: string[] = [];
let finish: string | null = null;
let usage: unknown;
const stream = await client.chat.completions.create({ model,
  messages: [{ role: 'user', content: 'Explain APIs in one sentence.' }],
  max_tokens: 128, stream: true, stream_options: { include_usage: true } });
try {
  for await (const chunk of stream) {
    if ('error' in chunk) throw new Error('Gateway stream failed');
    if (chunk.usage) usage = chunk.usage;
    for (const choice of chunk.choices ?? []) {
      if (choice.delta.content) parts.push(choice.delta.content);
      if (choice.finish_reason) finish = choice.finish_reason;
    }
  }
  if (finish !== 'stop') throw new Error('Incomplete stream; inspect Usage before replay');
} catch (error) {
  // Preserve partial output locally and a sanitized request ID; do not replay automatically.
  throw error;
} finally {
  stream.controller.abort();
}
const answer = parts.join('');
// Return answer and observed usage under the application's privacy/logging policy.
```

An initial HTTP failure and a stream error after HTTP 200 are separate paths. A 429/503 may be retried only with `Retry-After`, absent `x-should-retry: false`, and a bounded application retry policy; `maxRetries: 0` prevents hidden SDK replays. Missing usage requires reconciliation through Usage. Tool/SSE behavior and structured JSON output remain model-dependent; do not infer guarantees just because an endpoint accepts a field.
