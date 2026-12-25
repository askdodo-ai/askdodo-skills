---
name: askdodo-audio-speech
description: Askdodo TTS, voices and pricing. Round each segment up to whole microUSD before adding costs.
---

# Askdodo audio speech

Use this skill for speech synthesis, not voice design or music. Inspect the current `tts` row before selecting voice or controls. A catalog `custom_voices: true` is not a complete voice-creation contract. Preserve the user's script and privacy; acquire approval for substantive script rewrites.

Choose chunk boundaries based on sentences and the actual `max_input_chars`; `qwen3-tts-1-7b` currently lists only 36 characters, while other routes differ. Recheck live limits instead of assuming a universal 4K limit. Do not add unsupported SSML or pronunciation dictionaries. A numeric speed control must lie within the exact row's bounds; null speed means no established control.

Read-only arithmetic is available in [askdodo-audio](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio) when installed: `python3 scripts/audio_cost.py --model chatterbox-hd --text-file narration.txt` from that skill directory. For `per_1k_characters`, first apply the published step/minimum/rounding to each segment's Unicode code-point count to obtain `billed_chars`. Then `segment_microUSD = ceil(billed_chars * price_microusd / 1000)` and `total_USD = sum(segment_microUSD) / 1_000_000`. Round each segment's charge separately before summing; `billing_rule` describes how to obtain `billed_chars`, not a numeric multiplier. Example checked 2026-12-25: 1,000 Chatterbox HD code points cost USD 0.0575. Kokoro English floors 1,999 characters to one 1,000-character block, minimum one block; do not round every route up to 1K.

Python standard-library example after authorization (one paid synchronous call, no automatic retry):

```python
import json, os, urllib.request
from pathlib import Path
text = Path('narration.txt').read_bytes().decode('utf-8')
if not 0 < len(text) <= 4096:
    raise ValueError('Refresh Chatterbox limit and split the approved script explicitly')
request = urllib.request.Request('https://gateway.askdodo.com/api/v1/audio/speech',
    data=json.dumps({'model':'chatterbox-hd','input':text,'voice':'Aurora','response_format':'wav'}).encode(),
    headers={'Authorization':'Bearer '+os.environ['ASKDODO_API_KEY'], 'Content-Type':'application/json',
             'User-Agent':'Askdodo-Skills/1.0', 'Accept':'audio/wav'})
with urllib.request.urlopen(request, timeout=180) as response:
    audio = response.read()
# Inspect validity/listen before delivery; an HTTPError exits before writing.
Path('narration.wav').write_bytes(audio)
```

Keep the estimated and submitted text identical. The byte decode above preserves original Unicode code points, including both CR and LF in Windows line endings; normalizing line endings changes the billable count and the script. Re-estimate after any intentional text changes.

Measure and listen end to end. Verify pronunciation, omissions, clipping and pauses; compare every chunk to the approved text. Preserve exact voice/settings across chunks and inspect joins. A duration estimate from word count is not a duration guarantee. Deliver actual audio and measured duration, script and settings; track additional takes as paid requests.

## Independent speech execution map

Read the [audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [overview](https://askdodo.com/askdodo-api/overview/) and [prices](https://askdodo.com/askdodo-api/pricing/audio/). Select `tts`, an actual voice, output format, language, speed/controls and character limit. Null controls establish no support. Count Unicode code points (`len(text)` in Python, `[...text].length` in JavaScript); apply the exact billing step/minimum/rounding separately to each chunk and ceil the final microUSD. Missing rates are unknown.

After authorization, send JSON `POST /audio/speech` with `model`, `input`, `voice`, `response_format` and only supported controls. It returns binary audio, so check status before writing and verify the resulting codec. Synchronous speech is not deduplicated, and an interrupted stream is charged once audio has started. Do not retry an uncertain call automatically.

Long speech on an `async_generation: true` row can use the same speech body with `POST /audio/generations`, MP3 or WAV where supported. Save `id`; query `GET /audio/generations/{id}` until `completed`, obeying `Retry-After` (normally 2s); `queued`/`in_progress` are pending and `failed` is terminal even on HTTP 200. Download `/audio/generations/{id}/content` with the same key. Honor `expires_at` (seven days after generation); expired query/content returns 410. Stop at terminal state or the agreed deadline. Seed/music bodies differ from TTS; do not reuse this body for them.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-create-audio](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-create-audio) for delivery planning, [askdodo-audio](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio) for the standalone cost script, [askdodo-audio-generation](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio-generation) for async retrieval, and [askdodo-voice-design](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-voice-design) for custom-voice limits. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
