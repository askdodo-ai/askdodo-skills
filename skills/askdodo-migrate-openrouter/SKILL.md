---
name: askdodo-migrate-openrouter
description: Migrate an existing OpenRouter API integration to Askdodo while mapping exact model IDs, removing provider-specific options, and preserving deliberate rollback.
---

# Migrate OpenRouter to Askdodo

Use the [official migration guide](https://askdodo.com/askdodo-api/guides/migrate-from-openrouter/) and [operation guide](https://askdodo.com/askdodo-api/overview/). Inspect the application's actual client, configuration and required features. Keep the original connection recoverable; change only the integration the user selected. No other skill is required.

## Verify the destination

Read the public catalog without credentials:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text' \
  | jq '.data[] | select(.id == "glm-5-3") | {id, dodo}'
```

`z-ai/glm-5.3` → `glm-5-3` is a documented candidate, not a general prefix-removal rule. Match each current source model to an exact destination ID and verify `chat_completions`, limits, tools, vision and structured output as required. Same-name models do not prove identical deployments or behavior. If no suitable mapping exists, report it before changing traffic.

## Make the scoped change

Replace `https://openrouter.ai/api/v1` with `https://gateway.askdodo.com/api/v1`. Use a separate server-side `ASKDODO_API_KEY`; never send an OpenRouter key to Askdodo. Remove OpenRouter attribution headers `HTTP-Referer` and `X-Title` from the destination connection.

Remove or explicitly replace OpenRouter `provider`, `models`, `plugins` and `transforms` options. Unknown fields may be discarded, so HTTP success cannot validate routing or privacy requirements. Audit reasoning and service tiers separately. Preserve ordinary Chat messages and streaming only after checking required model features.

Minimal destination body for `POST /api/v1/chat/completions`:

```json
{"model":"glm-5-3","messages":[{"role":"user","content":"Explain this integration in one sentence."}],"max_tokens":128,"stream":false}
```

Send JSON to `https://gateway.askdodo.com/api/v1/chat/completions` with `Authorization: Bearer $ASKDODO_API_KEY` and `Content-Type: application/json`. Recheck the example model before use. Existing OpenAI clients can be reused; disable automatic retries for a controlled initial trial (`max_retries=0` in Python, `maxRetries: 0` in JavaScript). Do not install a nonexistent Askdodo SDK or require MCP.

## Verify and retain rollback

Public GETs are free discovery, not authenticated acceptance tests. Review current rates and spending controls before an authorized trial POST, which can spend Credits. Token limits govern output, not total spend. For streams request `stream_options.include_usage` as needed, handle empty-choice chunks and errors after headers, and do not replay interrupted output blindly. Preserve request IDs and inspect Usage after uncertain outcomes. Never log keys or private prompts.

Validate existing relevant local checks without adding tests. Restore the original host, model and its own credential together if rollback is requested. Balances and billing records remain separate. Deliver the concrete diff, feature gaps, rollback steps and validation scope; do not claim paid verification when only metadata was checked.
