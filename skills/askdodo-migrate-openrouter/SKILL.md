---
name: askdodo-migrate-openrouter
description: Migrate OpenRouter integrations to Askdodo with model mapping and deliberate rollback.
---

# Migrate OpenRouter to Askdodo

Use the [official migration guide](https://askdodo.com/askdodo-api/guides/migrate-from-openrouter/) and [operation guide](https://askdodo.com/askdodo-api/overview/). Inspect the application's actual client, configuration and required features. Keep the original connection recoverable; change only the integration the user selected. No other skill is required.

## Verify the destination

Read the public catalog without credentials (this filter requires `jq`; `-e` fails if the model is absent):

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text' \
  | jq -e '.data[] | select(.id == "glm-5-3") | {id, dodo}'
```

`z-ai/glm-5.3` → `glm-5-3` is a documented candidate, not a general prefix-removal rule. Match each current source model to an exact destination ID and verify `chat_completions`, limits, tools, vision and structured output as required. Same-name models do not prove identical deployments or behavior. If no suitable mapping exists, report it before changing traffic.

## Make the scoped change

Replace `https://openrouter.ai/api/v1` with `https://gateway.askdodo.com/api/v1`. Use a separate server-side `ASKDODO_API_KEY`; never send an OpenRouter key to Askdodo. Remove OpenRouter attribution headers `HTTP-Referer` and `X-Title` from the destination connection.

Remove or explicitly replace OpenRouter `provider`, `models`, `plugins` and `transforms` options. Unknown fields may be discarded, so HTTP success cannot validate routing or privacy requirements. Audit reasoning and service tiers separately. Preserve ordinary Chat messages and streaming only after checking required model features.

Minimal destination body for `POST /api/v1/chat/completions`:

```json
{"model":"glm-5-3","messages":[{"role":"user","content":"Explain this integration in one sentence."}],"max_tokens":512,"stream":false}
```

Send JSON to `https://gateway.askdodo.com/api/v1/chat/completions` with `Authorization: Bearer $ASKDODO_API_KEY` and `Content-Type: application/json`. Recheck the example model before use. Existing OpenAI clients can be reused; disable automatic retries for a controlled initial trial (`max_retries=0` in Python, `maxRetries: 0` in JavaScript).

## Verify and retain rollback

Public GETs are free discovery, not authenticated acceptance tests. Review current rates and spending controls before an authorized trial POST, which can spend Credits. Token limits govern output, not total spend. For streams request `stream_options.include_usage` as needed, handle empty-choice chunks and errors after headers, and do not replay interrupted output blindly. Preserve request IDs and inspect Usage after uncertain outcomes. Never log keys or private prompts.

Run relevant local checks. Restore the original host, model and its own credential together if rollback is requested. Balances and billing records remain separate. Deliver the concrete diff, feature gaps, rollback steps and validation scope; do not claim paid verification when only metadata was checked.

## Implement and verify the migration

Use this server-side Python connection with the exact current compatible destination ID; it creates no request until `create` is invoked. Reuse the project's OpenAI dependency:

```python
import os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
                base_url='https://gateway.askdodo.com/api/v1',
                max_retries=0, timeout=120)
# Paid-capable; execute only within authorized inference scope.
result = client.chat.completions.create(model='glm-5-3',
    messages=[{'role': 'user', 'content': 'Hello'}], max_tokens=512)
choice = result.choices[0]
message, usage = choice.message, result.usage
if choice.finish_reason != 'stop' or not (message.content or '').strip():
    raise RuntimeError('Incomplete trial: inspect usage and output; do not automatically resubmit')
```

For both examples, require `finish_reason == 'stop'` and nonempty content before accepting the migration. A 2026-12-25 trial with a 128-token allowance returned HTTP 200 with `finish_reason: length` and empty content; 512 succeeded for the checked `glm-5-3` trial. Reasoning also consumes the allowance and can be billed. This limit is not guaranteed to suffice for every prompt or future model configuration. Inspect usage and obtain any additional spend authorization before a larger trial; do not append or resubmit automatically.

Prepare the code/configuration diff first, preserve the old provider configuration for rollback, and run existing local validation without new paid inference by default. For an authorized trial, bound input/output and request count; verify response shape, tool/SSE behavior, usage and final cost. Roll back if a required capability or privacy condition is unmet; a 200 alone is not acceptance. Do not forward old account balances, provider-specific payment/identity settings, keys or unsupported request parameters.

Use [**askdodo-auth**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-auth), [**askdodo-models**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-models), [**askdodo-text-routing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-text-routing), [**askdodo-chat**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-chat), [**askdodo-billing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) and [**askdodo-troubleshooting**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-troubleshooting) by name as needed. These are optional; if absent use the public operation guide and direct HTTP in this skill. Keep existing request/job IDs private when recovering uncertain work. For Responses or coding-tool integration distinguish native declarations from Gateway conversion: ordinary Chat-capable models can use converted Responses/Messages, while native translation retains its separate constraints. Verify the client's required feature subset rather than requiring native `responses` membership or assuming complete upstream parity. Return the change, route evidence, unresolved feature gaps, actual checks and rollback steps.
