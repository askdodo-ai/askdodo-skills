# Python: resume and download an existing async audio job

This standard-library example resumes an authorized job; it does not create or re-create audio. Set `AUDIO_ID` privately to the returned `id`. Use only where the host allows the media download. See the [overview](https://askdodo.com/askdodo-api/overview/) and [audio catalog](https://gateway.askdodo.com/v1/api-models?type=audio).

```python
import json, math, os, time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

base = 'https://gateway.askdodo.com/api/v1/audio/generations/'
job_url = base + quote(os.environ['AUDIO_ID'], safe='')
headers = {'Authorization': 'Bearer ' + os.environ['ASKDODO_API_KEY'],
           'User-Agent': 'Askdodo-Skills/1.0'}
deadline = time.monotonic() + 1800
while time.monotonic() < deadline:
    try:
        with urlopen(Request(job_url, headers={**headers, 'Accept': 'application/json'}), timeout=120) as response:
            result = json.load(response)
            wait = response.headers.get('Retry-After', '2')
    except HTTPError as error:
        if (error.code in (429, 503) and error.headers.get('Retry-After')
                and error.headers.get('x-should-retry', '').lower() != 'false'):
            wait = error.headers['Retry-After']
            result = {'status': 'in_progress'}  # Query retry only; no submission.
        else:
            raise
    if result['status'] == 'completed':
        # Same gateway and key, unlike a third-party CDN URL.
        with urlopen(Request(job_url + '/content', headers={**headers, 'Accept': 'application/octet-stream'}), timeout=120) as response:
            output = response.read()
        Path('output.audio').write_bytes(output)
        break
    if result['status'] == 'failed':
        raise RuntimeError('Audio job failed; inspect billing_status privately, do not regenerate automatically')
    if result['status'] not in ('queued', 'in_progress'):
        raise RuntimeError('Unexpected job status; inspect current contract')
    try:
        seconds = max(1, math.ceil(float(wait)))
    except (ValueError, OverflowError):
        seconds = 2
    time.sleep(min(seconds, max(0, deadline-time.monotonic())))
else:
    raise TimeoutError('Still pending; retain id and resume later')
```

Check returned `expires_at`, `charge_microusd`, `usage` and `billing_status` when present. Do not print private prompts or job identifiers. After expiry, both query/content return 410. Detect actual container and codec before choosing an extension; listen fully and confirm speech completeness. A successful HTTP response with `failed` is still a failed generation; refunds can be asynchronous.
