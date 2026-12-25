---
name: askdodo-create-video
description: Deliver Askdodo video projects with shot planning, budgeted generation and local assembly.
---

# Askdodo create video

Convert the brief into a shot list with duration, framing, subject action, camera motion, continuity cues, input assets and output settings. Establish target total duration, platform, resolution, aspect ratio, narration/ambient audio requirements and budget. Do not add music on your own. Honor the host's music rules for every generated or embedded soundtrack; a video API is not a workaround.

Select source-based operations when identity or continuity requires them. Validate source rights, face restrictions and file limits before estimating. Quote every shot's configuration using the quote schema below. Include approved retry capacity and any narration or image preparation; distinguish total project cost from base video generation. A free quote does not authorize the paid queue.

After authorization, submit one job per approved shot and retain a private shot-to-model/queue map. Resume polling unfinished jobs instead of regenerating a whole sequence. Review the first finished shot for continuity before spending on remaining dependent shots. Reject broken movement, warped subjects, unwanted text, audio artifacts and mismatched product details; change only the failing shot within the agreed allowance.

For assembly, download outputs under the host's media rules, inspect them with `ffprobe`, and normalize codecs, resolution and frame rate before concatenating. Do not assume model filenames imply codecs. The local assembly example below removes generated audio when a silent cut was requested; do not add sound implicitly:

```sh
ffmpeg -i shot01.mp4 -an -vf 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1' -c:v libx264 -pix_fmt yuv420p normalized01.mp4
# Repeat for approved shots. Create shots.txt with lines: file 'normalized01.mp4'
ffmpeg -f concat -safe 0 -i shots.txt -c copy assembled.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of json assembled.mp4
```

Use crop instead of padding only when the composition permits it. Inspect the entire exported timeline, transitions, actual duration, sync and final frame. Deliver the MP4, selected source clips, captions if requested, shot manifest and estimated/settled costs. If generation remains pending at the agreed deadline, deliver the resumable state rather than claim completion.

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

[askdodo-video-generation](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-generation) for API execution, [askdodo-video-cost](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-cost) for exact text-only tiers, [askdodo-video-budget](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-video-budget) for project totals, and [askdodo-explainer-video](https://github.com/askdodo-ai/askdodo-skills/tree/main/skills/askdodo-explainer-video) for narration-led delivery. These are optional navigation by installed skill name; the official links and REST instructions here remain usable when installed alone.
