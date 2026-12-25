---
name: askdodo-audio
description: Use the Askdodo audio API for text-to-speech, speech transcription, and supported asynchronous audio workflows, with model-specific voices, limits, billing estimates, and job recovery. Use when the user chooses Askdodo audio; discover the exact generation contract before sound or music submission.
---

# Askdodo audio

Use the [API overview](https://askdodo.com/askdodo-api/overview/), [live audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), and [audio pricing rules](https://askdodo.com/askdodo-api/pricing/audio/). This standalone skill does not require another skill or grant paid-generation permission.

The shell examples require `curl`; catalog filters and JSON construction require `jq`. Set `ASKDODO_API_KEY` privately before authenticated calls. Example model IDs and prices are public-documentation snapshots, not results of paid end-to-end validation. Replace job variables only with values returned by your own authorized request.

## Route by capability

Read the public catalog before selecting an ID:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=audio' \
  | jq '.data[] | select(.id == "chatterbox-hd" or .id == "whisper-large-v3-p")'
```

Use `capability` to distinguish `tts`, `stt`, `t2a`, and `voice_design`. A voice-design price does not establish a speech-generation contract. Select only an operation the user requested; do not create custom voices, upload recordings, or purchase Credits as an incidental step.

- **Speech:** `POST /api/v1/audio/speech`. Check `voices`, `default_voice`, `response_formats`, `speed`, `controls`, languages and `max_input_chars`. A null control does not establish support. Some TTS routes allow async generation; verify `async_generation` and the current request example.
- **Transcription:** multipart `POST /api/v1/audio/transcriptions`. Check input formats, `max_file_bytes`, synchronous duration, `async_max_duration_seconds`, formats, timestamp granularities and diarization. Do not assume all models support language hints, speaker labels or word timestamps.
- **Long speech or audio generation:** `POST /api/v1/audio/generations`, then query its returned `id`. The catalog does not supply every request-body field. Read the selected model's current API example before constructing a generation payload; do not guess whether a route takes `input`, `prompt`, duration, references, lyrics or voice controls.
- **Music:** follow the host's music policy. Use a third-party music model only when the user explicitly requests that specific model; choosing Askdodo alone is not a request for an arbitrary music model. Do not reconstruct protected music. Generic original music should follow the host's default music tool workflow.

Establish script/source, output format, language, desired voice, duration and budget. Inspect or listen to user-provided source material where the host supports it. Do not silently upload confidential recordings or use a public file host to make inputs accessible. Check retention before submission: `zero_data_retention` concerns model content retention, not account/billing records or the gateway's async output lifetime.

## Estimate the exact billing rule

`pricing.price_microusd / 1000000` is USD per the listed unit. One Credit is USD 0.01. Apply `billing_rule` step, minimum and rounding to each request, then round the final microUSD fee upward. Missing pricing is unknown, not free. Compare like operations rather than sorting unlike units.

Snapshot examples checked 2026-12-25, to refresh from live rows before use:

| Route | Published basis | Example estimate |
| --- | --- | --- |
| `chatterbox-hd` | USD 0.0575 / 1,000 Unicode code points, actual-character billing | 1,000 code points: 5.75 Credits |
| `whisper-large-v3-p` | USD 0.0069 / minute, whole seconds rounded up, minimum 1 second | 60 measured seconds: 0.69 Credits |
| `seed-audio-1-5` | USD 0.00275 / original output second | 60 original seconds: 16.5 Credits; initial 360-second reservation: 99 Credits |
| `elevenlabs-music-v2-5` | USD 0.01329 / second, 60-second blocks rounded up | 30 requested seconds bills 60: 79.74 Credits |
| `minimax-music-2-6` | USD 0.207 / generation | 20.7 Credits; no published requested-duration option |

TTS counts Unicode code points, not tokens or JavaScript UTF-16 length. Not all TTS rounds upward: `kokoro-english` uses full 1,000-character blocks rounded down with a 1-block minimum. STT uses file-header duration including encoder padding. Seed t2a reserves maximum duration then settles on `original_duration` before speed adjustment. Music per-second routes bill requested duration under their step rule; per-generation routes charge once at acceptance. Do not apply one generic estimate formula to all rows.

There is no audio quote endpoint established by these sources. Present the calculated estimate and any maximum reservation. Obtain missing authorization before paid submission; catalog browsing, setup and sample code do not authorize spending. Use environment-provided `ASKDODO_API_KEY`; never echo it, commit it, enable shell tracing around it, or attach it to a result CDN request.

## Speech example: paid only after authorization

The current example model supports `Aurora` and WAV, with a 4096-character input limit. Refresh its row before use. `curl` writes the binary response locally; on failure inspect HTTP status and error body before treating the file as audio.

```sh
curl --fail-with-body -sS --max-time 180 \
  'https://gateway.askdodo.com/api/v1/audio/speech' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Content-Type: application/json' \
  --output 'speech.wav' --data-binary @- <<'JSON'
{
  "model": "chatterbox-hd",
  "input": "Hello from Askdodo. This is an original narration example.",
  "voice": "Aurora",
  "response_format": "wav"
}
JSON
```

Synchronous audio is not deduplicated. Never automatically retry a timeout, `502` or `504`: a second call can charge again. Streamed synchronous TTS is charged once audio starts; later interruption or caller disconnect is not refunded. Check Usage and get authorization for another paid attempt when the prior outcome is uncertain.

## Transcription example: paid upload after authorization

Use the user's authorized file at `recording.wav`, not an invented recording. `curl` supplies multipart Content-Type. The snapshot Whisper route accepts WAV, up to 26,214,400 bytes and 600 seconds, with JSON output and async support; refresh limits first.

```sh
curl --fail-with-body -sS -i --max-time 180 \
  'https://gateway.askdodo.com/api/v1/audio/transcriptions' \
  -H "Authorization: Bearer $ASKDODO_API_KEY" \
  -H 'Prefer: respond-async' \
  -F 'model=whisper-large-v3-p' \
  -F 'file=@recording.wav' \
  -F 'response_format=json'
```

Save returned `id` privately. Query `GET /api/v1/audio/transcriptions/{id}` with the same key; HTTP `202` means processing. Honor `Retry-After` (normally 10 seconds). At most five async transcriptions can run per account; a full queue returns `429 rate_limit_exceeded` with `Retry-After: 10` and is not charged. Results expire seven days from submission and then return `404`.

## Async audio generation lifecycle

After obtaining the selected route's current body schema and paid authorization, submit once to `/audio/generations` and save `id`. Query `GET /api/v1/audio/generations/{id}` with the same key. HTTP 200 can mean `queued`, `in_progress`, or `failed`; inspect body status rather than HTTP success alone. Honor `Retry-After` (normally 2 seconds), and use the actual returned terminal-success state from the current contract. On failure inspect `billing_status` for refund progress.

After completion, download `GET /api/v1/audio/generations/{id}/content` with the same API key. Outputs are retained seven days after generation; `expires_at` is authoritative. After expiry, query and content both return `410 expired`. Queries do not charge again. Stop at success, failure, expiry or the agreed wait deadline; preserve resumable job state instead of creating another job.

## Recovery and delivery

- On `400`/`413`/`422`, inspect validation, file size/format and policy details. Do not retry unchanged policy-rejected input.
- On `401`/`403`, resolve access without exposing the key. On `402`, distinguish insufficient Credits from `api_key_spend_limit_exceeded`; do not change limits or add funds automatically.
- On `429`/`503` with `Retry-After`, wait before a bounded retry. `x-should-retry: false` overrides automatic retries. Image/video/transcription terminal errors can carry `error.job_id`; preserve it privately. Failed non-streamed media jobs are refunded, potentially asynchronously.
- For uncertain async generation/transcription submissions, query saved IDs or check Usage first. Identical content/file and parameters with the same key within 10 minutes are deduplicated; failed/refunding/refunded tasks are excluded, so restarting them creates a new paid request. This rule does not apply to synchronous audio.

Deliver actual playable audio or the transcript in the requested format, with exact model/voice/settings and estimated versus observed usage. Confirm binary outputs are valid media rather than an error response. Keep private recordings, transcripts, job IDs and signed links out of public logs and repository artifacts.

## Tool discovery and navigation

If Askdodo MCP is connected, inspect the runtime tool list and schemas; use only a tool that actually supports the selected operation. Do not guess tool names or assume a free catalog call authorizes generation. The REST examples above remain the fallback.

[askdodo-audio-speech](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-speech) for narration, [askdodo-audio-transcription](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-transcription) for captions, [askdodo-audio-generation](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-generation) for async tasks, [askdodo-voice-design](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-voice-design) for verified contract limits, and [askdodo-create-audio](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-create-audio) for creative delivery. Navigate by installed skill name; no sibling installation is required.

## Read-only cost helper

Use [scripts/audio_cost.py](scripts/audio_cost.py) with Python standard library, no key. Examples: `python3 scripts/audio_cost.py --model chatterbox-hd --characters 1000`; `python3 scripts/audio_cost.py --model whisper-large-v3-p --seconds 60 --async`; `python3 scripts/audio_cost.py --model seed-audio-1-5 --seconds 60`. `--text-file narration.txt` counts UTF-8 text locally without uploading. Every invocation estimates one request, applies the exact unit/step/minimum/rounding, and rejects mismatched or out-of-limit inputs. Seed seconds mean original output, not requested duration; the maximum reservation is separate. `--generation` supports fixed per-generation pricing without promising duration; `--voices 1` only estimates published voice-design cost and does not establish an executable contract. Exit 2 means no supported estimate.

## Documented async TTS body

For async TTS, send the same speech JSON body to `POST /api/v1/audio/generations` for rows with `async_generation: true`, using MP3 or WAV when supported. For example: `{"model":"chatterbox-hd","input":"An original narration.","voice":"Aurora","response_format":"wav"}`. Save `id`; query `/audio/generations/{id}` until `completed`, then download `/audio/generations/{id}/content` with the same key. `queued`/`in_progress` are pending and `failed` is terminal even on HTTP 200. Review current controls/limits and authorization first. This established TTS shape must not be reused for Seed or music payloads.

## Implementation reference

Read [references/async-python.md](references/async-python.md) when you need bounded standard-library polling and authenticated content download. Examples are not evidence of paid end-to-end execution or permission to spend.
