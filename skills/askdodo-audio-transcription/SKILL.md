---
name: askdodo-audio-transcription
description: Transcribe authorized audio through Askdodo, including multipart upload, model-specific timestamps or diarization, async polling, and subtitle quality checks.
---

# Askdodo audio transcription

Inspect the authorized source's duration, bytes, format and privacy needs. Use the [live audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [overview](https://askdodo.com/askdodo-api/overview/) and [audio prices](https://askdodo.com/askdodo-api/pricing/audio/). Match `capability: stt`, input formats, `max_file_bytes`, sync duration and `async_max_duration_seconds`; async support does not imply unlimited duration.

Choose output deliberately. Whisper Large V3 currently lists SRT/VTT and segment timestamps, not word timestamps or diarization. Scribe v2 lists word/segment timestamps and diarization; Parakeet lists neither timestamps nor diarization. These are catalog capabilities, not quality rankings. Do not fabricate speakers or timecodes when unsupported. Preserve uncertainty and inaudible spans; speaker labels do not identify real people.

Estimate from file-header duration including encoder padding, applying that row's seconds step and minimum, converting per-minute price by dividing by 60, then ceiling final microUSD. Snapshot 2026-12-25: 60 seconds Whisper costs USD 0.0069; Scribe bills 60-second steps, so 61 seconds bills 120. Each split upload has its own minimum/rounding. Optional read-only helper in [askdodo-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio): `python3 scripts/audio_cost.py --model whisper-large-v3-p --seconds 60 --async`.

Submit multipart only after upload/spend authorization (no JSON/base64 transcription body):

```sh
curl --fail-with-body -sS -i --max-time 180 \
  https://gateway.askdodo.com/api/v1/audio/transcriptions \
  -H "Authorization: Bearer $ASKDODO_API_KEY" -H 'Prefer: respond-async' \
  -F 'model=whisper-large-v3-p' -F 'file=@recording.wav' -F 'response_format=json'
```

Persist returned `id` (also inspect `x-askdodo-job-id`). Poll `GET /api/v1/audio/transcriptions/{id}` with the same key; HTTP 202 means pending and normally `Retry-After: 10`. At most five async transcriptions run per account; a full queue returns 429 with no charge. Results expire seven days after submission and then return 404. Stop on a terminal error, success or agreed deadline; save the response in the format actually returned. Do not write JSON error text into an SRT file or assume JSON schemas are identical across formats.

For long sources, prefer a supported async route within its limit. If splitting is necessary, use an approved local media workflow and record exact offsets/overlap. Remove duplicate overlap text once, add offsets to genuine returned timestamps, and inspect joins. Review named entities, numbers, punctuation, language and ambiguous speech against the recording. Validate SRT/VTT order, nonnegative times, cue overlap and playback sync before delivery. Translation and summarization are separate requested outputs; do not silently replace a transcript with either.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio) for billing and general recovery, [askdodo-create-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-audio) for transcript delivery, [askdodo-explainer-video](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-explainer-video) for caption integration, and [askdodo-privacy](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) for recordings. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.

## Timestamp and async format controls

The Askdodo API contract uses optional multipart `language` (ISO 639-1), `timestamp_granularities[]` (only listed values, with `verbose_json`) and `diarize` where supported. For async work, choose result `response_format` and granularities on the GET query; request diarization at submission. `diarized_json` on retrieval requires diarization to have been enabled. SRT/VTT are plain text constructed from segment timing. `verbose_json` segments contain `id`, `start`, `end`, `text`; do not require upstream-native SDK fields such as tokens/log probabilities. Unknown submission fields reject instead of being silently forwarded.
