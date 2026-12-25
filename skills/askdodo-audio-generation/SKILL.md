---
name: askdodo-audio-generation
description: Handle Askdodo asynchronous audio generation with verified model contracts, original-versus-requested duration billing, content downloads, and expiry recovery.
---

# Askdodo audio generation

Use this skill for the async audio lifecycle, not a presumed universal request schema. Read the [audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [overview](https://askdodo.com/askdodo-api/overview/) and [pricing rules](https://askdodo.com/askdodo-api/pricing/audio/). Distinguish long TTS from `t2a`, voice design and transcription. Capability/price metadata alone does not establish body fields.

## Audio job contract, including long-text async TTS

Use these wire fields for every `/audio/generations` job, including long-text TTS. The paths below are relative to `https://gateway.askdodo.com/api/v1`:

| Step | Public interface | Required handling |
| --- | --- | --- |
| Submit once | `POST /audio/generations` → HTTP `202`, response field `id` | Save that `id` privately as `AUDIO_ID`; keep the same API key for this job. |
| Poll | `GET /audio/generations/{id}` | Read `status`: `queued` / `in_progress` are pending; `completed` permits download; `failed` is terminal even on HTTP `200`. |
| Download | `GET /audio/generations/{id}/content` | Use the same key, only after `completed`; verify the downloaded media. |
| Expiry | Query and content return HTTP `410`, `expired` | Honor `expires_at`; stop rather than automatically creating another paid job. |

The successful audio submission identifier is `id`, not image `job_id`, video `queue_id`, or a diagnostic `error.job_id`. Never substitute those fields into audio polling/download paths. Application bookkeeping such as `submitted`, `downloaded` or an expiry flag is local state, not an additional API `status` value. In particular, handle `410 expired` as the expiry response rather than inventing a successful poll body with `status: expired`.

The API uses separate bodies for these operations; check the selected model against the [overview](https://askdodo.com/askdodo-api/overview/) and live catalog before execution:

- Async TTS: the same `model`, `input`, `voice` and supported controls as `/audio/speech`, sent to `/audio/generations`; async output is MP3 or WAV where supported. Check `async_generation: true` and the row's formats. This is preferable to a synchronous long text that may exceed its generation wait.
- Seed `t2a`: `model`, `prompt`, optional `audio_config` (`format`, `sample_rate`, `speech_rate`, `loudness_rate`, `pitch_rate`, `enable_subtitle`), `references` and `watermark` as documented. References accept up to three documented objects using speaker/audio/image fields; validate the exact public model restrictions before any upload. Do not infer valid values for optional nested settings from their names.
- Music `t2a` rows (catalog lists `lyrics`): `model`, `prompt`, optional `lyrics` only where listed, `duration_seconds` only where published, `instrumental` only where supported and not combined with lyrics, and `audio_config.format`. Other fields reject. Do not submit music absent explicit user selection of the particular model and host permission.

Minimal async speech example, paid only after authorization:

```sh
curl --fail-with-body -sS -i https://gateway.askdodo.com/api/v1/audio/generations \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -H 'Content-Type: application/json' \
  --data '{"model":"chatterbox-hd","input":"This is an original short narration.","voice":"Aurora","response_format":"wav"}'
```

Minimal Seed request shape is `{"model":"seed-audio-1-5","prompt":"An original spoken welcome in a calm clear voice","audio_config":{"format":"wav"}}`. Refresh prompt limits and classify the intended output before calling; no optional references are needed for this example. If the current public contract is unavailable or contradicts a row, stop before submission rather than guess.

Seed Audio settles on actual `original_duration` before speed adjustment, rounded upward to whole seconds; reserve the model maximum initially (Seed Audio 1.5 currently 360s at USD 0.00275/s = USD 0.99 maximum reservation). This is not a requested-duration guarantee. ElevenLabs Music v2.5 bills requested duration in 60s blocks (30s → 60 billed, USD 0.7974); MiniMax Music 2.6 bills USD 0.207 per generation without a published requested-duration option. Refresh all rates and limits. Missing/unsupported duration inputs must be rejected, not interpolated.

For music, use a third-party model only when the user explicitly requests that particular model, subject to host rules; generic original music follows the host's default tool workflow. Do not reproduce protected music, fetch protected recordings, silently add music to other work, or suggest another provider to evade a host limitation.

After authorization and verified payload construction, submit once, then retain `id`. Terminal success is `status: completed`; the response may include `charge_microusd`, `usage` and `billing_status`. The following are query/download operations for an existing authorized job:

```sh
curl --fail-with-body -sS -i \
  "https://gateway.askdodo.com/api/v1/audio/generations/$AUDIO_ID" \
  -H "Authorization: Bearer $ASKDODO_API_KEY"
# Only after the current contract reports successful completion:
curl --fail-with-body -sS \
  "https://gateway.askdodo.com/api/v1/audio/generations/$AUDIO_ID/content" \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -o output.audio
```

HTTP 200 alone is insufficient: `queued`/`in_progress` are pending, `failed` is terminal and `billing_status` describes refund progress. Poll using `Retry-After`, normally 2 seconds; stop on terminal state or agreed deadline. Query/download require the same key. Outputs last seven days after generation, with `expires_at` authoritative; expired endpoints return 410. Do not resubmit an expired job without new paid authorization.

Validate the actual file container/codec, listen to the complete result, and compare required speech/sounds, timing, silence and artifacts with the approved brief. Keep originals before format conversion. Deliver playable media, actual duration, exact model/settings and estimated versus settled cost; incomplete jobs remain resumable work.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-audio-speech](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-speech) for speech requests, [askdodo-audio-transcription](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-transcription) for STT, [askdodo-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio) for live cost arithmetic, and [askdodo-create-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-audio) for editorial review. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
