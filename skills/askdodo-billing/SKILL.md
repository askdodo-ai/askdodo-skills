---
name: askdodo-billing
description: Explain Askdodo Credits, reservations, settlement, refunds and account spending limits.
---

# Reconcile Askdodo API costs

Use for budgets, unexpected 402s, pending reservations and refund questions. Read the [current billing rules](https://askdodo.com/askdodo-api/overview/) and [pricing directory](https://askdodo.com/askdodo-api/pricing/), then inspect the exact current model/configuration. API and workspace share account Credits but can differ in availability and price. **1 Credit = USD 0.01.** Viewing public catalogs is free; generation may spend Credits. Use the documented read-only balance/usage endpoints below; do not invent top-up, refund or payment mutation APIs. For account-wide review use the signed-in [Usage page](https://askdodo.com/askdodo-api/usage/) and official account billing controls.

## Separate four amounts

| Amount | Meaning | Consequence |
| --- | --- | --- |
| Estimate/quote | Published rates applied to an explicit workload | Not a guaranteed final charge; a video quote is free and does not lock a price |
| Reservation | Credits held for accepted work/output allowance | Reduces available balance and consumes key limit headroom before settlement |
| Final charge | Settled usage/configuration and rounding | Compare with Usage rather than assuming the estimate was exact |
| Refund | Automatic release/return for eligible failed work | Asynchronous; `Refunding` can appear before completion |

A key's limit is **lifetime net spend plus pending reservations**, not monthly or daily. An account balance increase cannot fix a key limit. Expiry rejects new requests from 00:00 UTC that date; accepted work continues. Do not raise limits or buy Credits without the user's authorized account change.

## Match the billing unit

- Text: input/output/cache read/cache write are separate USD-per-million-token rates; include reasoning tokens when billed. Peak/off-peak and long-context tiers need their exact conditions. Output allowance affects reservation; `max_tokens` does not cap the whole bill. Interrupted text/streams pay for usage already produced.
- Embeddings and decisions: token pricing; decisions separately price input and output, not questions. Text rates in `dodo.price` use `microUSD/1M_tokens`; token-count × microUSD rate / `10^12` yields USD. Embedding/decision `pricing` similarly publishes million-token microUSD rates.
- Images/video: exact accepted configuration locks price and charges once, without text token fees. Compare input operation, resolution, duration, audio, counts and references. `POST /api/v1/video/quote` returns **USD**, not Credits, and needs the actual pricing inputs; do not submit generation just to estimate.
- Audio: follow `pricing.billing_rule`. TTS counts Unicode code points. STT uses uploaded-file header duration including encoder padding. Seed Audio reserves maximum duration then refunds the difference; bills `original_duration` before speed adjustment, rounded up to a second. Music per-second rows charge requested duration; per-generation rows charge once at acceptance. Final microUSD is rounded up.

Read-only catalog example:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=text'
```

Exact uncached token estimate in Python:

```python
from decimal import Decimal
# Example arithmetic only: substitute currently published rates and workload.
input_rate_microusd = Decimal('230000')
output_rate_microusd = Decimal('920000')
usd = (1000 * input_rate_microusd + 256 * output_rate_microusd) / Decimal(10**12)
credits = usd * 100
# Excludes cache, tool/search rounds, time/context tiers and settlement rounding.
```

## Refund and uncertain-result handling

Failed image/video/audio jobs are normally refunded automatically. Exception: streamed synchronous TTS charges once audio begins; later failure/disconnect is not refunded. A refund can be pending; HTTP failure alone does not prove its completion. Queries do not charge again. Retain the existing private job/request ID and inspect Usage, status and `billing_status` where present.

Text, embeddings, decisions and synchronous audio are not deduplicated. Do not replay a timeout/disconnect or `x-should-retry: false` automatically. Media deduplication is conditional; failed/refunding/refunded jobs may create a new charge when submitted again. An accepted 202 means poll existing work. For 429/503 obey `Retry-After` only when `x-should-retry` is not false.

Return the units, workload, exact ID/configuration, source/fetch time, estimate versus observed reservation/charge/refund, and the smallest authorized next action. Keep keys, private prompts and signed URLs out of billing diagnostics. Use [**askdodo-compare-prices**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-compare-prices), [**askdodo-video-cost**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost), [**askdodo-api-keys**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-api-keys) or [**askdodo-troubleshooting**](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-troubleshooting) when available; otherwise use the public catalog and signed-in Usage controls above.

## Read account and calling-key billing metadata

These **authenticated reads expose private account information** and require authorization to access the account, even though they do not generate output. Base: `https://gateway.askdodo.com/api/v1`. Balance is account-wide; API usage is restricted to requests sent with the calling key. Other keys' requests and web-app chats are not included. The signed-in Usage UI has a different account-level view.

| GET endpoint | Response and scope |
| --- | --- |
| `/billing/balance` | String `balance_microusd`, `available_microusd`, `balance_usd`, `available_usd`; `server_time` Unix microseconds. Balance may be negative; 1 Credit = 10,000 microUSD |
| `/billing/usage` | `{data: [...], next_cursor}`; rows include request/key IDs, model/type/status and lifecycle timestamps |
| `/billing/usage/{request_id}` | That request plus `billing_status`, steps and charges; shape varies by modality. Another key's ID returns the same 404 as an unknown ID |
| `/billing/usage/summary` | UTC window and observation time; `totals`, `daily`, `monthly`, `by_model` |
| `/rate-limits` | Account modality limits and extra shared per-model buckets; missing fields are unpublished, not unlimited |

Reconcile with the exact signed integer strings `balance_microusd` and `available_microusd`; preserve their negative signs. `balance_usd` and `available_usd` are display strings truncated toward zero to whole cents, not exact decimal conversions. A negative sub-cent amount can display as `0.00`. Do not assert that a displayed USD string multiplied by 1,000,000 equals its microUSD field or detailed charges; use the microUSD fields for exact arithmetic and comparisons.

Usage list and summary accept `from`/`to` ISO 8601 instants (default last 7 days, at most 90 days, from before to), exact `model`, uppercase `type` (`TEXT`, `IMAGE`, `VIDEO`, `AUDIO`, `EMBEDDING`, `DECISION`) and `status` (`RUNNING`, `COMPLETED`, `FAILED`, `STOPPED`). List only: `limit` 1–100 (default 20), `cursor`; pass `next_cursor` with unchanged filters, stopping at null. `key_id` is not accepted (400): the calling key defines the scope.

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/billing/balance' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}"
curl --fail-with-body -sS --get 'https://gateway.askdodo.com/api/v1/billing/usage' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  --data-urlencode 'limit=20' --data-urlencode 'type=TEXT'
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/billing/usage/YOUR_REQUEST_ID' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}"
curl --fail-with-body -sS --get 'https://gateway.askdodo.com/api/v1/billing/usage/summary' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  --data-urlencode 'type=TEXT'
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/rate-limits' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}"
```

Summary counts/token/amount fields are strings, including `held_microusd`, `charged_microusd`, `refunded_microusd`, `net_microusd`; preserve exact decimal arithmetic. Billing reads, quotes and job queries share per-account read RPM. Read balance once per batch instead of per request; paginate usage at a bounded pace, obey 429 `Retry-After`, and never collect unrelated private usage merely to price a public model. 401/403 require key/access correction; a 404 request lookup cannot distinguish another key's request from absence. Keep IDs private and report the scope limitation rather than concluding no charge occurred.
