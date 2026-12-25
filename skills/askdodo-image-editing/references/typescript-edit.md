# TypeScript multipart source edit

Use Node 20+ with a TypeScript runner/tooling. This is **one paid edit**, only after permission to upload the actual local source and spend for the selected configuration. Refresh the [Flux 3 row](https://gateway.askdodo.com/v1/api-models?type=image) and [overview](https://askdodo.com/askdodo-api/overview/) first. No submission retries are enabled.

```ts
import { readFile } from 'node:fs/promises';
const key = process.env.ASKDODO_API_KEY;
if (!key) throw new Error('Set the key privately');
const source = await readFile('product.png'); // Inspect source and validate catalog file limits first.
const form = new FormData();
form.set('model', 'flux-3');
form.set('resolution', '1K');
form.set('image', new Blob([source], { type: 'image/png' }), 'product.png');
form.set('prompt', 'Change only the backdrop to pale sage; preserve the product silhouette, color, label and materials.');
form.set('response_format', 'url');
const response = await fetch('https://gateway.askdodo.com/api/v1/images/edits', {
  method: 'POST', headers: { Authorization: `Bearer ${key}`, Prefer: 'respond-async' },
  body: form, signal: AbortSignal.timeout(180_000),
}); // FormData sets its own multipart Content-Type/boundary.
if (!response.ok) throw new Error(`Submission HTTP ${response.status}; inspect privately before retrying`);
const body = await response.json();
const jobId = body.job_id ?? response.headers.get('x-askdodo-job-id');
if (response.status === 202 && !jobId) throw new Error('Accepted but ID missing; inspect Usage');
// Persist jobId privately immediately. 202 is accepted, not a failure.
// Resume GET /images/{jobId}?response_format=url using the same key and Retry-After.
```

For multiple images use `form.append('image', blob, filename)` in the exact model's role order; `set` would replace a previous part. Verify minimum/maximum counts, each image's pixels/bytes and total body size. Do not append private references without upload permission. A `mask` has its own restricted model/tier contract and extra-input billing; it is not an ordinary additional reference. Do not pass remote URLs in the edit `image` field.
