---
name: askdodo-embeddings
description: Build Askdodo text or multimodal embedding requests, batch document indexing and vector retrieval with exact dimensions, input limits and token pricing.
---

# Embed documents and queries

Use for retrieval/indexing integration. Decide whether the input is text only or multimodal, choose the exact model and dimensions, and retain that configuration with the index. Public discovery needs no key:

```sh
curl --fail-with-body -sS 'https://gateway.askdodo.com/v1/api-models?type=embedding'
```

Inspect `operations`, `context_length`, `input_modalities`, `output_dimensions` or `dimensions`, `encoding_formats`, privacy and `pricing`. A name containing “vision” does not prove this route accepts images. Never mix vectors from different models/dimensions in one index; rebuild or version the index when changing them.

## Text batching

`POST https://gateway.askdodo.com/api/v1/embeddings` accepts one nonempty string or **1–32 nonempty strings** and `encoding_format: float` or `base64`. No integer token arrays, images, streaming or dimensions overrides. Total text is limited to **512 KiB**; every input must fit the model context under the Gateway's conservative UTF-8 byte bound, so “fits my tokenizer” is insufficient. Chunk documents before batching; preserve document ID, chunk order and source offsets locally.

```sh
# Paid-capable; verify the current model before authorized execution.
curl --fail-with-body -sS 'https://gateway.askdodo.com/api/v1/embeddings' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  -H 'Content-Type: application/json' --data-binary @- <<'JSON'
{"model":"bge-m3-p","input":["Returns are accepted within 30 days.","Shipping takes three working days."],"encoding_format":"float"}
JSON
```

The text result is an OpenAI-style list: `data[]` contains `index` and `embedding`, with `model` and token `usage`. Reassociate by **index**, not arrival assumptions. Validate count, unique indices, finite numeric values and expected dimensions before writing the index. `base64` is encoded vector data; do not treat its characters as numeric coordinates.

Python batch and query retrieval (requires the existing `openai` dependency):

```python
import math, os
from openai import OpenAI
client = OpenAI(api_key=os.environ['ASKDODO_API_KEY'],
    base_url='https://gateway.askdodo.com/api/v1', max_retries=0, timeout=120)
model = 'bge-m3-p'  # Revalidate; currently publishes 1024 dimensions.
docs = ['Returns are accepted within 30 days.', 'Shipping takes three working days.']
reply = client.embeddings.create(model=model, input=docs, encoding_format='float')
vectors = {row.index: row.embedding for row in reply.data}
if len(reply.data) != len(docs) or set(vectors) != set(range(len(docs))):
    raise ValueError('Missing or duplicate embedding indices')
if any(len(v) != 1024 or not all(math.isfinite(x) for x in v) for v in vectors.values()):
    raise ValueError('Invalid document vector')
query = client.embeddings.create(model=model, input='When can I return an item?',
                                 encoding_format='float').data[0].embedding

def cosine(a, b):
    if len(a) != len(b) or not all(math.isfinite(x) for x in a + b):
        raise ValueError('Invalid vector dimensions or values')
    denom = math.sqrt(sum(x*x for x in a) * sum(x*x for x in b))
    if not denom:
        raise ValueError('Zero vector')
    return sum(x*y for x, y in zip(a, b)) / denom

ranked = sorted(((cosine(query, vectors[i]), docs[i]) for i in range(len(docs))), reverse=True)
```

Adapt model-specific query/document instruction conventions where documented. Cosine similarity is a retrieval signal, not a factual confidence score. For production, validate the selected dimension against each vector and handle empty/duplicate data before persistent writes.

## Multimodal is a separate operation

Only a row with `operations: ["embeddings/multimodal"]` uses `POST /api/v1/embeddings/multimodal`. It accepts **1–32 content objects**, not a text-string batch. Example text-only content for the current multimodal route:

```json
{"model":"skylark-embedding-vision-u","input":[{"type":"text","text":"A red ceramic cup"}],"dimensions":1024}
```

For an image, this route accepts a nested `image_url.url` **data URI** with JPEG/PNG/WebP content; remote HTTPS image links are not accepted by this embedding contract. Each decoded image is at most 4 MiB. Each text object is at most 100,000 UTF-8 bytes, with 512 KiB total text. Construct from a user-authorized local asset rather than exposing a private file URL:

```python
import base64
from pathlib import Path
image = Path('authorized-image.png').read_bytes()
if len(image) > 4 * 1024 * 1024:
    raise ValueError('Image exceeds 4 MiB')
body = {'model': 'skylark-embedding-vision-u', 'dimensions': 1024,
        'encoding_format': 'float', 'input': [
          {'type': 'text', 'text': 'A red ceramic cup'},
          {'type': 'image_url', 'image_url': {
             'url': 'data:image/png;base64,' + base64.b64encode(image).decode('ascii')}}]}
# Submit body to /api/v1/embeddings/multimodal only with inference authorization.
# Verify the actual file format matches the MIME type; extension alone is insufficient.
```

Optional `instructions` has a 16 KiB UTF-8 limit. Pure-text multimodal input can request `sparse_embedding: {"type":"enabled"}` (or `disabled`); do not combine sparse mode with images. Preserve returned sparse indices/values separately from the dense vector. Use only listed dimensions (currently 1024/2048 for this row) and its documented image content format when images are needed; do not move Chat `image_url` payloads onto standard `/embeddings`. Multimodal returns `data` as one embedding **object**, not the standard text endpoint's `data[]` array: use `data.embedding` and validate the selected dimension. It combines the content collection into one vector, rather than producing a vector per object. Check the current [embedding model reference](https://askdodo.com/askdodo-api/models/embedding/) before constructing image inputs.

Text/image input rates are separately published in microUSD per **million tokens**; divide rate × tokens by `10^12` for USD. Usage, rounding and any image tokenization determine actual cost. Privacy varies by exact model: a Private text model's retention claim does not cover a different multimodal route or the local vector database. Treat vectors and retrieved source text as potentially sensitive.

400/413: shrink or correct inputs; 404: refresh model/operation; 429/503: obey `Retry-After` unless `x-should-retry: false`. Embeddings are not deduplicated; inspect Usage after uncertain outcomes instead of automatic replay. Continue with [**askdodo-models**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-models), [**askdodo-privacy**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-privacy) or [**askdodo-troubleshooting**](https://github.com/fabledodo/askdodo-skills/tree/main/skills/askdodo-troubleshooting) when present; otherwise use the public catalog and [operation guide](https://askdodo.com/askdodo-api/overview/). Deliver index configuration, chunk mapping, usage and checks actually performed.
