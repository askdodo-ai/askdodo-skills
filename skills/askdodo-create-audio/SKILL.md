---
name: askdodo-create-audio
description: Deliver Askdodo narration or supported audio outputs from a brief, with script approval, model-specific billing, listening review, and exports.
---

# Askdodo create audio

Identify whether the user needs speech, transcription, or another supported audio task. For narration, establish audience, language, exact script, pronunciation, tone, format, approximate duration and budget. Speak the script as written; edits to factual claims or names should be reviewed before generation. Obtain permission for any uploaded voice/reference material and avoid representing a designed voice as a real person's authorized performance.

Route speech to a catalog `tts` row and choose an actual listed voice. Estimate each chunk separately, including minimum blocks and retries. Split long narration at sentence/paragraph boundaries within the model's character limit, retaining the same voice/settings; do not silently discard text or assume every model accepts SSML. Reading speed is an estimate: render, measure, then shorten the script or use a supported speed control when timing matters.

For generic original music use the host's default music workflow. Askdodo music models may be used only when the user explicitly requests that specific third-party model, under host rules. Do not reproduce protected melodies/hooks or fetch protected recordings. Choosing Askdodo alone is not a choice of a particular music model. Do not add music to narration or suggest another generator to evade restrictions.

Listen to the actual complete audio. Check omissions, repeated words, names, language, pacing, clipping, silence, and audible artifacts. Verify the container and codec with `ffprobe`; raw PCM needs its documented sample rate/channel metadata before conversion. Normalize/trim only when requested or needed for the deliverable, retaining the original. Concatenate only compatible chunks, then check joins and total duration. A new vocal take costs again; repair only failed segments within the remaining authorization.

Deliver playable audio, final script, voice/model/settings, measured duration and costs. For transcription, deliver the requested text/subtitle format with uncertainty preserved instead of hallucinating inaudible speech.

## Example: a short welcome narration

For a 20-second onboarding welcome, first approve the exact script and names. A practical brief is a warm, clear built-in English voice, WAV master and MP3 delivery, no music. Count the final script's Unicode code points before estimating; choose `chatterbox-hd`/`Aurora` only if its current catalog voice, format and limits match the brief. Render one take, measure it with `ffprobe`, then edit the text if it misses the timing; do not promise exact duration from the character count.

A supported synchronous body is `{"model":"chatterbox-hd","input":"Welcome. Your workspace is ready. Open your first project and choose where you would like to begin.","voice":"Aurora","response_format":"wav"}`. Submit it to `/audio/speech` only under the approved spend. Listen for “workspace,” pause placement and a clean end, compare the entire script, then convert the approved master if requested:

```sh
ffprobe -v error -show_entries format=duration:stream=codec_name,sample_rate,channels -of json welcome.wav
ffmpeg -i welcome.wav -c:a libmp3lame -b:a 192k welcome.mp3
```

Retain the WAV master, MP3, exact script and cost. If a word is clipped, record the failed take and decide whether an authorized new take is needed; exporting a truncated file is not completion.

## Independent speech execution map

Read the [audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio), [overview](https://askdodo.com/askdodo-api/overview/) and [prices](https://askdodo.com/askdodo-api/pricing/audio/). Select `tts`, an actual voice, output format, language, speed/controls and character limit. Null controls establish no support. Count Unicode code points (`len(text)` in Python, `[...text].length` in JavaScript); apply the exact billing step/minimum/rounding separately to each chunk and ceil the final microUSD. Missing rates are unknown.

After authorization, send JSON `POST /audio/speech` with `model`, `input`, `voice`, `response_format` and only supported controls. It returns binary audio, so check status before writing and verify the resulting codec. Synchronous speech is not deduplicated, and an interrupted stream is charged once audio has started. Do not retry an uncertain call automatically.

Long speech on an `async_generation: true` row can use the same speech body with `POST /audio/generations`, MP3 or WAV where supported. Save `id`; query `GET /audio/generations/{id}` until `completed`, obeying `Retry-After` (normally 2s); `queued`/`in_progress` are pending and `failed` is terminal even on HTTP 200. Download `/audio/generations/{id}/content` with the same key. Honor `expires_at` (seven days after generation); expired query/content returns 410. Stop at terminal state or the agreed deadline. Seed/music bodies differ from TTS; do not reuse this body for them.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-audio-speech](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-speech) for speech controls, [askdodo-audio-transcription](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-transcription) for transcripts, [askdodo-audio-generation](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-audio-generation) for async contracts, and [askdodo-voice-design](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-voice-design) for verified capability limits. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
