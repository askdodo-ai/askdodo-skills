---
name: askdodo-voice-design
description: Assess Askdodo voice-design contracts, custom-voice support, consent and per-voice costs.
---

# Askdodo voice design

Use for requests to design a new voice or understand custom voices. This is distinct from choosing a built-in TTS voice, cloning a recording, or changing an existing voice. Do not present those operations as interchangeable.

Read the [live audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [audio pricing](https://askdodo.com/askdodo-api/pricing/audio/) and [API overview](https://askdodo.com/askdodo-api/overview/). Public catalog snapshot checked 2026-12-25 establishes `minimax-voice-design`, `capability: voice_design`, `per_voice`, `microUSD/voice`, price 3,467,250 microUSD = USD 3.46725 = 346.725 Credits, one-voice minimum and whole-voice upward rounding. The row declares `zero_data_retention: false`. This catalog evidence establishes the published price; the limited preview acceptance below does not validate every route or subsequent TTS use.

The Askdodo API contract uses `POST /api/v1/audio/voices/design`. The JSON body uses `model`, `prompt` (up to 2,000 characters), and optional `preview_text` (up to 500). The response includes `voice_id`, `voice_models` and `preview_audio`. Use the returned ID as `voice` only on a returned compatible TTS model; do not assume compatibility with every speech row.

After the user authorizes creating and paying for one new voice, this documented shape is usable:

```sh
curl --fail-with-body -sS https://gateway.askdodo.com/api/v1/audio/voices/design \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -H 'Content-Type: application/json' \
  --data '{"model":"minimax-voice-design","prompt":"An original calm adult narrator, clear articulation, moderate pace, warm low register","preview_text":"This is a short original narration sample."}'
```

Refresh the [catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [overview](https://askdodo.com/askdodo-api/overview/) and current model contract before execution. Keep `voice_id` private, inspect the actual `preview_audio` representation rather than guessing whether it is base64 or a URL, and listen before using it in a paid narration. The public material establishes the returned fields but does not establish design streaming, async polling, a universal preview format, enumeration, deletion, ownership, exclusivity, persistence guarantees, or a complete retry/deduplication contract for this endpoint. Do not promise them or blindly retry a disconnected design request; check Usage first. A separate TTS call is separately billed. The catalog `custom_voices: true` is supporting capability metadata, not a promise of a voice-management API.

One authorized original adult-voice preview was accepted on 2026-12-25. Its `preview_audio` was an object with `format: mp3` and base64 `data`; strict decoding and MP3 decoding succeeded. For an already returned JSON object `result`, handle that observed shape locally:

```python
import base64
from pathlib import Path
preview = result.get('preview_audio')
if not isinstance(preview, dict):
    raise ValueError('Inspect the returned preview representation')
format_name, data = preview.get('format'), preview.get('data')
if not isinstance(format_name, str) or not isinstance(data, str):
    raise ValueError('Expected string preview format and base64 data')
if format_name.lower() != 'mp3':
    raise ValueError('Verify this returned format before decoding or naming the file')
audio = base64.b64decode(data, validate=True)
if not audio:
    raise ValueError('Empty preview')
Path('preview.mp3').write_bytes(audio)
```

Verify the actual codec and decode the complete file (for example with `ffprobe` and `ffmpeg -v error -i preview.mp3 -f null -`), then play it through the host's supported audio workflow and listen before acceptance. Do not assume every model returns this representation or format. This single preview check does not establish voice persistence, later TTS compatibility, every route's success, or a universal lifecycle contract; keep the returned voice ID private.

Free discovery remains possible without design or spend:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=audio' \
  | jq '.data[] | select(.capability == "voice_design" or .custom_voices == true)'
```

If a connected MCP tool exposes voice design, inspect its actual schema and lifecycle before use. Otherwise use the verified REST shape above. If the live public contract no longer agrees, stop and explain the discrepancy rather than inventing fields or redirecting to another provider.

Prepare an original descriptive brief if useful: perceived age range, accent/language, pace, pitch range, texture and intended use. Avoid asserting a designed voice is a real person's performance. For supplied recordings or identifiable voice imitation, establish rights and the host's applicable restrictions before upload; do not silently clone. A built-in voice may satisfy a narration request only when the user accepts that alternative, with its own TTS cost and controls.

Estimate design and separate TTS charges, obtain authorization, retain the returned voice ID privately, and verify the resulting voice through its preview. Do not promise ownership, exclusivity, deletion, persistence or commercial rights absent published terms.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-audio-speech](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio-speech) for listed built-in voices, [askdodo-audio](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio) for per-voice estimation, [askdodo-privacy](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-privacy) for source handling, and [askdodo-billing](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-billing) for separate charges. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
