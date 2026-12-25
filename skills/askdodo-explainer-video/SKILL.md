---
name: askdodo-explainer-video
description: Deliver an Askdodo explainer video with script, shot budget, narration, captions and assembly.
---

# Askdodo explainer video

Start with product facts, audience, intended action, length, language, brand assets and spending ceiling. Inspect supplied assets and confirm upload/usage rights. Write a short narration with one verified claim per beat; do not invent metrics, testimonials or product features. Break it into a timed storyboard with columns for narration, visual action, on-screen copy, asset source, model/input operation, duration, cost and acceptance criterion.

Budget the complete deliverable: every generated shot, reference-image creation/editing, narration chunk, optional paid transcription, and an explicit number of replacement shots/takes. Local ffmpeg assembly has no Askdodo generation fee but may have environment costs; do not call the whole project free. Quote source-based video exactly; a low text-only tier cannot stand in for continuity work. Unknown items block an asserted total. Track available balance/reservations separately from estimated final charges. If over budget, simplify shots, use authorized stills locally, shorten the script or reduce variants before submission.

After authorization, produce narration and measure it before locking shot timing. Generate a representative product shot first; inspect fidelity before expanding. Persist each queue/job ID with its storyboard row. Download completed approved outputs, preserving originals. Regenerate only rejected shots within the retry budget. Stop for factual mismatch, source restriction or unresolved job state instead of consuming the remaining budget.

Assemble a consistent silent picture cut using the normalization/concat commands below. This example adds only the approved narration and an existing, reviewed SRT; it intentionally adds no music. Ensure the picture cut covers the complete narration and verify the planned runtime. `apad` extends a shorter narration with silence, and `-shortest` then ends at the picture duration; narration longer than the picture must be corrected before muxing.

```sh
ffmpeg -i picture.mp4 -i narration.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -af apad -shortest narrated.mp4
ffmpeg -i narrated.mp4 -i captions.srt -map 0:v:0 -map 0:a:0 -map 1:0 -c:v copy -c:a copy -c:s mov_text final.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of json final.mp4
```

For burned subtitles, verify local subtitle rendering/fonts first; keep a separate SRT even when burning. Do not infer word timing from text length: use actual listening or authorized timestamped transcription. Inspect the full exported clip: claims, subject identity, action coherence, narration intelligibility, caption timing and spelling, first/last frames, aspect ratio, duration and playback. Deliver MP4, captions, script/storyboard, asset provenance and planned/settled cost ledger. A pending job is pending, not a finished shot.

## Example: 30-second desk-light explainer

Use only supplied, verified product facts. For a desk light with a documented adjustable arm and warm-light setting, a concrete plan is:

| Timeline | Approved narration | Picture and source | Caption/acceptance |
| --- | --- | --- | --- |
| 00:00–00:10 | “A clearer workspace begins with light where you need it.” | Authorized hero photo; slow local pan or quoted i2v | Exact light silhouette/color; title visible long enough to read |
| 00:10–00:20 | “Adjust the arm to bring the light closer to your task.” | Actual adjustment demonstration or verified feature source | No invented joint or motion range; caption follows the actual spoken timing |
| 00:20–00:30 | “Choose the warm setting and make room for focused work.” | Supplied warm-setting photo plus approved call to action | Do not claim brightness, battery life or eye-health benefits without evidence |

These time ranges are editorial slots, not fake word timestamps. Render narration, measure its real length, then adjust holds and gaps before picture assembly. A local still pan avoids a paid generation only if the user accepts that visual treatment. If any scene needs generated continuity, quote the actual reference inputs; do not reuse a pure t2v subtotal. Budget one replacement shot explicitly and decide whether captions are aligned manually from listening or from separately authorized STT.

Retain `scene-01.mp4`, `scene-02.mp4`, `scene-03.mp4`, narration, `captions.srt` and the budget/asset manifest. Normalize all clips to one frame rate, dimensions and codec before concat (see the command below); then inspect the complete final export, not just each shot.

```sh
ffmpeg -i scene-01.mp4 -an -vf 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1' -c:v libx264 -pix_fmt yuv420p normalized-01.mp4
# Normalize the remaining approved clips; shots.txt lists them in timeline order.
ffmpeg -f concat -safe 0 -i shots.txt -c copy picture.mp4
```

Do not add generated music to the plan. Inspect supplied embedded audio under host music rules before reuse; strip unwanted soundtrack during local normalization when appropriate.

## Independent video execution map

Read the [video catalog](https://gateway.askdodo.com/v1/api-models?type=video), [overview](https://askdodo.com/askdodo-api/overview/) and [prices](https://askdodo.com/askdodo-api/pricing/video/). Match exact ID, operation/input kind, resolution, duration tier, aspect ratio, audio and reference inputs. Do not interpolate missing tiers. Model/input changes require a new estimate.

| Stage | Contract |
| --- | --- |
| Free quote | `POST /video/quote`: exact `model`, `resolution`, `duration`, input selector (`text`, `image`, or `video`) plus documented relevant reference/advanced fields. Response `quote` is USD; it is not a price lock. Never blindly copy an entire queue body into a quote |
| Paid submission | After authorization, JSON `POST /video/queue`: `model`, `prompt` when required, `resolution`, supported duration/controls and actual source fields, without the quote-only `input` selector. Save returned `model`, `queue_id` |
| Existing job | `POST /video/retrieve` with returned `model`, `queue_id`. HTTP 200 `PROCESSING` is pending; honor `Retry-After` (normally 5s). `COMPLETED` has actual `video_url`, `download_url`, `expires_at` |
| Delivery | Download actual output under host rules before expiry; do not send API authorization to media hosts. Stop at terminal result or agreed deadline. Generation may take up to one hour; queries last about seven days. `/video/complete` is optional, not cancellation |

Quote omits `prompt`, `image_url`, `video_url`, `aspect_ratio`, `audio` and `audio_url`. Keep applicable `seed`, `negative_prompt`, `prompt_extend` and `audio_setting` the same as queue because they can affect channel selection and price; `audio_setting` differs from the queue's `audio` toggle. For v2v/lip sync, quote measured input-video seconds, but omit queue `duration` when using `video_url`. Validate aspect/audio separately against the row.

Validate input file count, bytes, duration, codec, dimensions, role order and base64 body expansion. Gateway media URL fields require HTTPS:443, public hosts, no credentials, final 200 without compression and at most three redirects. Upstream reference URLs follow their own fetch rules. Do not make private assets public. Seedance IDs containing `seedance-2` reject realistic human faces in image/video inputs. Quote reference charges explicitly; Wan 3.0 reference-video quote tiers exclude the extra per-second input fee.

## Connection, authorization, and recovery

If Askdodo MCP is connected, discover its actual tools and inspect their schemas first. Use a tool only when it supports this operation and exposes the needed cost/input controls. Do not guess tool names. Otherwise use REST at `https://gateway.askdodo.com/api/v1` with environment-provided `ASKDODO_API_KEY` and `Authorization: Bearer ...`. Catalog GETs need no key; 1 Credit is USD 0.01, and microUSD / 1,000,000 is USD.

Catalog browsing, preparing code, and estimating do not authorize paid execution. An authorized creation request may proceed within its agreed scope and budget; obtain missing upload/spend authorization before submission. Never print keys, expose signed output URLs or publish private inputs. Check the selected row's privacy before upload: anonymized identity permits content processing; private retention claims do not erase account or billing records. Do not make private files public to satisfy URL input requirements.

Save returned job identifiers and settings privately immediately. Poll existing jobs; a timeout is not evidence of rejection. Queries do not charge again. Respect `Retry-After`; `x-should-retry: false` overrides retries. Fix validation/size errors, stop unchanged policy rejections, and distinguish insufficient Credits from `api_key_spend_limit_exceeded` on 402. Do not top up or change account limits implicitly. Review Usage before repeating an uncertain submission. Async media uses documented same-key/content 10-minute deduplication; failed/refunding/refunded jobs are excluded. Synchronous audio has no deduplication: never automatically repeat an uncertain 502/504 or disconnect. A fresh creative revision or restart is another paid request.

## Related skills

[askdodo-create-video](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-create-video) for local normalization/concat, [askdodo-video-budget](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-budget) for the ledger, [askdodo-audio-speech](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio-speech) for narration, [askdodo-audio-transcription](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-audio-transcription) for timed captions, and [askdodo-product-photoshoot](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-product-photoshoot) for product fidelity. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
