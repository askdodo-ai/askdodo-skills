# Seed Translation native Responses contract

Use only for `seed-translation-u` after checking the current catalog. These constraints do not apply to ordinary text models using Gateway conversion.

## Translation request

`POST https://gateway.askdodo.com/api/v1/responses`. This constrained route accepts top-level `model`, `input`, `stream` (false), `max_output_tokens` (positive integer) and `store` (false). `input` is a nonempty array of **user** messages; `content` is a nonempty array of **input_text** parts. Each has nonempty `text` and `translation_options.target_language`; `source_language` is optional. These language option names differ from Alibaba Chat MT's `source_lang`/`target_lang`.

```sh
# Paid-capable example: execute only within the user's inference authorization.
curl --fail-with-body -sS --max-time 120 \
  'https://gateway.askdodo.com/api/v1/responses' \
  -H "Authorization: Bearer ${ASKDODO_API_KEY:?Set ASKDODO_API_KEY}" \
  -H 'Content-Type: application/json' --data-binary @- <<'JSON'
{"model":"seed-translation-u","input":[{"role":"user","content":[{"type":"input_text","text":"The garden opens at nine.","translation_options":{"source_language":"en","target_language":"zh"}}]}],"stream":false,"store":false,"max_output_tokens":256}
JSON
```

Language codes: `ar cs da de en es fi fr hr hu id it ja ko ms nb nl pl pt ro ru sv th tr uk vi zh zh-Hant`. Recheck the current model contract before adding codes. This route rejects tools, instructions, previous-response state, other roles/content types, `store: true` and `stream: true`. `max_output_tokens` is an accounting/reservation allowance for this route; do not promise it enforces upstream translation length. Split long translations into coherent units based on the current context and output limits, preserving language and terminology context.

Python using standard HTTP semantics (requires `httpx`, reuse it only if installed):

```python
import os, httpx
body = {'model': 'seed-translation-u', 'stream': False, 'store': False,
        'max_output_tokens': 256,
        'input': [{'role': 'user', 'content': [{'type': 'input_text',
          'text': 'The garden opens at nine.',
          'translation_options': {'target_language': 'zh'}}]}]}
with httpx.Client(timeout=120) as client:
    response = client.post('https://gateway.askdodo.com/api/v1/responses',
        headers={'Authorization': 'Bearer ' + os.environ['ASKDODO_API_KEY']}, json=body)
    response.raise_for_status()
    result = response.json()
texts = [part['text'] for item in result.get('output', [])
         for part in item.get('content', []) if part.get('type') == 'output_text']
if not texts:
    raise RuntimeError('No translation text; inspect sanitized response and request ID')
translation = '\n'.join(texts)
```

Preserve the returned response ID, status and usage; a 200 alone does not prove all source content was translated. Check names, numbers, omissions and target language. Translation input/output token rates come from `dodo.price`; no published cache rate means unknown, not free. This route's current privacy fields do not establish zero retention or TEE. `store: false` is not a zero-retention guarantee.

400: fix the named unsupported field/language. 404: refresh the exact model. 401/402/403: fix key/account state through the public UI. Text requests are not deduplicated: after timeout/disconnect or `x-should-retry: false`, inspect Usage before another submission. See the [operation guide](https://askdodo.com/askdodo-api/overview/) for recovery.
