---
name: askdodo-auth
description: Configure Askdodo API authentication, server environment variables, SDK base URLs and safe credential diagnostics. Use for first connection or 401/403 errors.
---

# Authenticate to Askdodo

Use the user's existing HTTP client; keep the key in its server-side secret store or environment. Do not ask for the value in chat, print it, place it in browser JavaScript, commit it, or use inference just to test credentials. Obtain a key through the signed-in [API Keys page](https://askdodo.com/askdodo-api/keys/). Account access and Credits are separate from authentication.

## Select the correct connection

| Client | Base URL | Authentication |
| --- | --- | --- |
| OpenAI-compatible SDK | `https://gateway.askdodo.com/api/v1` | SDK `api_key` takes the raw key |
| Direct HTTP | Full operation URL | `Authorization: Bearer <key>` or `x-api-key: <key>` |
| Anthropic-compatible SDK | `https://gateway.askdodo.com/anthropic` | Same Askdodo key; Messages is `/anthropic/v1/messages` |

Do not add `/api/v1` twice or use a Venice/OpenRouter key. Catalog protocols are native declarations: ordinary Chat-capable models can also use Responses and Messages via Gateway conversion. Authentication works across these surfaces, but model capabilities and each endpoint's supported subset still apply; the native translation route is distinct. Public `GET /api/v1/models?type=all` and `GET /v1/api-models?type=text` require no key and do not validate one.

The user sets `ASKDODO_API_KEY` securely outside source code. Check presence without displaying it:

```sh
[ -n "${ASKDODO_API_KEY:-}" ] && echo 'Key is set' || echo 'Key is missing'
```

An authenticated, read-only account-limits request (requires authorization to access the account; no generation):

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/rate-limits' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}"
```

Python configuration, without making a request:

```python
import os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
                base_url='https://gateway.askdodo.com/api/v1',
                max_retries=0, timeout=120)
```

For TypeScript use `new OpenAI({apiKey: process.env.ASKDODO_API_KEY, baseURL: 'https://gateway.askdodo.com/api/v1', maxRetries: 0, timeout: 120000})` in server code. Reuse project dependencies; configuration is not an inference request.

## Diagnose without exposing secrets

401 means invalid, revoked or expired key; verify the server process sees the intended secret and restart only the relevant process if required. 403 means API access is not enabled; use official account/support controls. 402 concerns account available balance or the key spend limit, not an authentication failure. Never “fix” those by silently changing spending controls. One key works across protocols and model types; it shares the account Credits. Key expiry rejects new requests from 00:00 UTC on the expiry date; already accepted work continues.

Keep a sanitized HTTP status, error code/category, timestamp and request ID. Do not use `curl -v` with a real key. Rotate a compromised key through the public UI and replace the affected deployment secret; no key-management REST API is established here.

Continue with [**askdodo-api-keys**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-api-keys) for lifecycle, [**askdodo-chat**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-chat) for inference or [**askdodo-troubleshooting**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-troubleshooting) for recovery. If those skills are absent, this skill and the [operation guide](https://askdodo.com/askdodo-api/overview/) supply the connection and recovery rules. Deliver the configuration and checks performed; distinguish public discovery from authenticated access and paid execution.
