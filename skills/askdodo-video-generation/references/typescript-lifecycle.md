# TypeScript video lifecycle and source operations

Use Node 20+ with a TypeScript runner already available, or compile with the project's TypeScript tooling. This example is deliberately **retrieval only**: set private `MODEL` and `QUEUE_ID` from an already accepted request. It never queues a second job. The [overview](https://askdodo.com/askdodo-api/overview/) and [catalog](https://gateway.askdodo.com/v1/api-models?type=video) govern current capabilities and prices.

```ts
import { writeFile } from 'node:fs/promises';
import { setTimeout as pause } from 'node:timers/promises';

const { ASKDODO_API_KEY, MODEL, QUEUE_ID } = process.env;
if (!ASKDODO_API_KEY || !MODEL || !QUEUE_ID) throw new Error('Missing private job identity or key');
const deadline = Date.now() + 60 * 60 * 1000;
const identity = { model: MODEL, queue_id: QUEUE_ID };
function delay(r: Response): number {
  const value = Number(r.headers.get('Retry-After') ?? 5);
  return Number.isFinite(value) ? Math.max(1, Math.ceil(value)) * 1000 : 5000;
}
while (Date.now() < deadline) {
  const r = await fetch('https://gateway.askdodo.com/api/v1/video/retrieve', {
    method: 'POST', headers: { Authorization: `Bearer ${ASKDODO_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(identity), signal: AbortSignal.timeout(120_000),
  });
  const noRetry = r.headers.get('x-should-retry')?.toLowerCase() === 'false';
  if (!r.ok) {
    if (!noRetry && [429, 503].includes(r.status) && r.headers.has('Retry-After')) {
      await pause(Math.min(delay(r), Math.max(0, deadline - Date.now()))); continue;
    }
    throw new Error(`Retrieval HTTP ${r.status}; inspect redacted error and saved job`);
  }
  const result = await r.json();
  if (result.status === 'PROCESSING') {
    await pause(Math.min(delay(r), Math.max(0, deadline - Date.now()))); continue;
  }
  if (result.status !== 'COMPLETED') throw new Error('Unexpected terminal status; do not requeue');
  // Do not print signed URLs. Use the host's media workflow if direct downloading is restricted.
  const url = new URL(result.download_url);
  if (url.protocol !== 'https:' || !url.hostname || url.username || url.password) throw new Error('Invalid output URL');
  const media = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(120_000) });
  if (!media.ok) throw new Error(`Media HTTP ${media.status}`);
  await writeFile('clip.mp4', new Uint8Array(await media.arrayBuffer()));
  break;
}
if (Date.now() >= deadline) throw new Error('Waiting deadline reached; preserve identity and resume polling');
```

The actual output normally includes `video_url`, `download_url` and `expires_at`. Verify the downloaded codec/container with `ffprobe` and preview the whole file. Never send the gateway key to the output host. An expired link or processing state is not permission for a fresh paid job.

## Source-aware request construction

These are body patterns, not model IDs to guess. Select an exact current row and inspect that row's input limits first. `/video/queue` is paid; `/video/quote` is free and has its own schema. In a quote use `duration` for measured input-video length for v2v/lip-sync; in a queue body with `video_url`, omit `duration` because the input determines it.

Build quote with `model`, `resolution`, `duration`, optional `input` (`text`, `image`, `video`) and documented applicable reference/advanced fields. Omit `prompt`, `image_url`, `video_url`, `aspect_ratio`, `audio` and `audio_url`. Keep applicable `seed`, `negative_prompt`, `prompt_extend` and `audio_setting` identical to queue because they can change channel selection and price. `audio_setting` is not the queue's `audio` toggle. The `input` selector is quote-only: queue uses the actual source fields below. Validate queue aspect/audio against the selected row separately.

| Operation | Queue fields beyond exact `model`/`resolution` |
| --- | --- |
| i2v | `prompt`, `image_url`, supported `duration`, optionally `end_image_url` only where listed |
| v2v | `video_url`, `prompt` where supported; no `duration` with an input video |
| Lip sync | `video_url`, `audio_url`; check audio may be at most 0.5s longer than input video and exact per-model limits |
| Reference generation | `prompt`, supported `duration`, `reference_image_urls`/`reference_audio_urls` only where listed; do not combine first-frame or video fields without an explicit contract |
| Wan 3.0 multi-reference | Its supported reference-image/audio/video/document/web fields; reference video adds a separate per-second charge, rounded up per clip |

Concrete multi-asset shape after selecting and quoting the exact eligible row:

```json
{
  "model": "wan-3-0-video-u", "resolution": "480p", "duration": 5,
  "prompt": "The authorized product in Image 1 rotates slowly with the camera motion demonstrated in Video 1, no music",
  "reference_image_urls": ["https://YOUR_APPROVED_HOST/product.png"],
  "reference_video_urls": ["https://YOUR_APPROVED_HOST/camera-motion.mp4"]
}
```

The URL tokens are placeholders, not accessible media or authorization to publish files. Validate the catalog before use: Wan reference-video inputs currently require HTTPS, MP4 H.264/HEVC, each clip 2–15s, up to five clips, combined input duration ≤15s and bytes ≤20 MiB, and input seconds plus output duration ≤30s, subject to stricter row limits. Confirm side/aspect limits too. The tier quote does not include `extra_reference_video_second_price_microusd`; add it for each input clip rounded upward. Inspect the full prompt/reference contract when combining assets; unsupported combinations fail rather than degrade to text-only silently.

For a driving-audio operation, `audio_url` is different from a reference sound: select a model whose `input_limits.audio` supports it, verify duration and combinations, and do not add it merely to produce a soundtrack. Honor host music restrictions for embedded and generated music.
