---
name: askdodo-api-keys
description: Manage Askdodo API keys, rotation, expiry and spending limits through the account UI.
---

# Manage Askdodo API keys

Use for key lifecycle requests, deployment secret replacement and per-key spending controls. Use the signed-in [API Keys page](https://askdodo.com/askdodo-api/keys/). Creating, revoking or editing keys changes account state: perform only the user's authorized change, preserve a working rollback until replacement is verified, and never expose the key in chat or logs. No public key-management REST endpoints are established by this skill; do not guess `/keys`, `/api-keys`, balance or wallet APIs.

## Public lifecycle contract

- An account can have up to 10 keys; all share account Credits. A separate key helps attribute use and contain a deployment, but does not create a separate balance.
- Optional spend limit applies to the key's **lifetime net spend plus pending reservations**. It is not a daily/monthly reset budget or a rate limit.
- Optional expiry rejects new requests from **00:00 UTC on the specified date**; already accepted jobs continue. Convert the user's desired deadline carefully.
- 401 can mean invalid, expired or revoked. 402 can mean low account balance or key spend limit reached. Adding Credits does not remove a key limit.

## Rotation workflow

Identify the deployment and intended limit/expiry without requesting the secret value. Create the replacement in the UI within the 10-key account ceiling; store it directly in the deployment secret store as `ASKDODO_API_KEY`. Update the intended service, then verify a read-only authenticated endpoint if authorized. A public model GET cannot verify a key. Revoke the old key through the UI only when the authorized rollout no longer needs it; if compromise is suspected, prioritize revocation according to the user's incident scope. Record labels/expiry/rollout status, never values. Do not assume accepted media jobs stop or refunds complete merely because a key was revoked.

```sh
# Read-only account metadata; not a generation or key mutation.
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/rate-limits' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}"
```

Python equivalent using the standard library:

```python
import json, os
from urllib.request import Request, urlopen
request = Request('https://gateway.askdodo.com/api/v1/rate-limits',
                  headers={'Authorization': 'Bearer ' + os.environ['ASKDODO_API_KEY'],
                           'User-Agent': 'Askdodo-Skills/1.0', 'Accept': 'application/json'})
with urlopen(request, timeout=30) as response:
    limits = json.load(response)
# Consume locally; account details need not be pasted into support messages.
```

If UI access or control names differ, inspect the live page and report the precise available action. Do not create a key merely to view prices. Before raising a limit, show the concrete requested limit and how account balance/pending work affect it; do not treat a failed request as authorization to raise spending.

Use [**askdodo-auth**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-auth), [**askdodo-billing**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) and [**askdodo-troubleshooting**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-troubleshooting) when installed; otherwise use the [public operation guide](https://askdodo.com/askdodo-api/overview/) and the account UI. Return the actual lifecycle changes, verification and unresolved deployment dependencies without secrets.
