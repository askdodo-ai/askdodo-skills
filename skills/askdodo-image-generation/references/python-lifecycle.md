# Python image lifecycle

This standard-library example submits **one paid image** only when the requested model/settings/count/budget are already authorized. Refresh `chroma-u-p`, `t2i`, `1K` first. The source of the contract is the [API overview](https://askdodo.com/askdodo-api/overview/) and [image catalog](https://gateway.askdodo.com/v1/api-models?type=image). There is no automatic retry of submission. Run only where the host permits media downloads; otherwise return the actual output through its supported preview workflow.

```python
import json
import math
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

base = 'https://gateway.askdodo.com/api/v1'
headers = {'Authorization': 'Bearer ' + os.environ['ASKDODO_API_KEY'],
           'Content-Type': 'application/json', 'Prefer': 'respond-async',
           'User-Agent': 'Askdodo-Skills/1.0', 'Accept': 'application/json'}
payload = {'model': 'chroma-u-p', 'prompt': 'An original editorial photograph of a ceramic teapot on linen, no text',
           'resolution': '1K', 'response_format': 'url'}
request = Request(base + '/images/generations', data=json.dumps(payload).encode(), headers=headers)
# A disconnected submission may have been accepted. Do not rerun this program blindly.
with urlopen(request, timeout=180) as response:
    status = response.status
    body = json.load(response)
    job_id = body.get('job_id') or response.headers.get('x-askdodo-job-id')

# Persist job_id privately before proceeding; retain it for a separate resume query.
if status == 202 and not job_id:
    raise RuntimeError('Accepted but job ID missing; inspect private response/Usage')

def interval(response):
    try:
        return max(1, math.ceil(float(response.headers.get('Retry-After', '2'))))
    except (ValueError, OverflowError):
        return 2

deadline = time.monotonic() + 900
while status == 202:
    if time.monotonic() >= deadline:
        raise TimeoutError('Still pending; resume the saved job instead of submitting again')
    time.sleep(min(interval(response), max(0, deadline - time.monotonic())))
    query = Request(base + '/images/' + quote(job_id, safe='') + '?response_format=url',
                    headers={'Authorization': headers['Authorization'],
                             'User-Agent': headers['User-Agent'], 'Accept': 'application/json'})
    try:
        with urlopen(query, timeout=120) as response:
            status = response.status
            body = json.load(response)
    except HTTPError as error:
        if (error.code in (429, 503) and error.headers.get('Retry-After')
                and error.headers.get('x-should-retry', '').lower() != 'false'):
            response = error
            continue  # Query-only retry, bounded by deadline.
        raise

if status != 200:
    raise RuntimeError('Unexpected terminal HTTP status')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None

# Separate opener: never forwards the gateway Authorization to a CDN.
media_client = build_opener(NoRedirect())
for index, item in enumerate(body['data'], 1):
    url = item['url']
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Expected an HTTPS media URL without credentials')
    with media_client.open(Request(url), timeout=120) as media:
        image_bytes = media.read()
    # Confirm the actual image format before choosing final file extension.
    Path(f'image-{index}.bin').write_bytes(image_bytes)
```

Inspect actual dimensions, image type, subject fidelity and visible defects before export. The `.bin` suffix avoids claiming an unknown response is PNG; use the host image inspection or a local decoder to identify format. Keep prompts, job IDs and signed URLs private. Job IDs expire about seven days from creation; downloaded URL validity follows `expires_at`. A failed job can be refunded asynchronously; a new revision is a new paid job.
