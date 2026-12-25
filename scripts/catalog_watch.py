#!/usr/bin/env python3
"""Compare public model IDs, configurations, capabilities, privacy and prices without credentials."""
import argparse
import datetime
import hashlib
import json
import re
import urllib.request
from pathlib import Path

SOURCE = 'https://gateway.askdodo.com/v1/api-models?type=all'
ROOT = Path(__file__).resolve().parents[1]
# Presentation/revision fields can change without changing an API contract.
IGNORED = {'name', 'object', 'owned_by', 'catalog_revision', 'price_version', 'effective_at'}


def stable(value):
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items() if k not in IGNORED}
    if isinstance(value, list):
        return [stable(v) for v in value]
    return value


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def snapshot():
    request = urllib.request.Request(SOURCE, headers={'Accept': 'application/json', 'User-Agent': 'askdodo-skills-catalog-watch/0.1'})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.load(response)
    if not isinstance(payload, dict) or not isinstance(payload.get('data'), list) or not payload['data']:
        raise ValueError('Public catalog must return a nonempty data array')
    groups = {}
    for row in payload['data']:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not isinstance(row.get('type'), str):
            raise ValueError('Catalog row lacks string model ID/type')
        groups.setdefault((row['type'], row['id']), []).append(stable(row))
    records = []
    for (kind, model), rows in sorted(groups.items()):
        # Hash all same-ID configurations, retaining count and independently useful change classes.
        rows.sort(key=lambda row: json.dumps(row, sort_keys=True))
        prices, capabilities, privacy = [], [], []
        for row in rows:
            flat = {**row, **row.get('dodo', {})}
            prices.append({k: v for k, v in flat.items() if 'pric' in k or k == 'durations'})
            privacy.append({k: v for k, v in flat.items() if k in {'privacy', 'zero_data_retention', 'tee', 'uncensored', 'uncensored_level'}})
            capabilities.append({k: v for k, v in flat.items() if k not in {'id', 'type', 'dodo', 'durations'} and 'pric' not in k})
        records.append({'type': kind, 'id': model, 'configurations': len(rows), 'contract_sha256': digest(rows), 'pricing_sha256': digest(prices), 'capabilities_sha256': digest(capabilities), 'privacy_sha256': digest(privacy)})
    # Explicitly protect the README's no-reference, audio-enabled 720p sample quote.
    quotes = []
    for row in payload['data']:
        if row.get('id') in {'seedance-2-5-u', 'seedance-2-5-flash-u'} and row.get('capability') == 't2v' and row.get('resolution') == '720p':
            quotes.append({'id': row['id'], 'capability': row['capability'], 'resolution': row['resolution'], 'parameters': stable(row.get('parameters', {})), 'pricing': stable(row.get('pricing', {})), 'durations': [d for d in row.get('durations', []) if d.get('duration_seconds') in (5, 10)]})
    quotes.sort(key=lambda row: json.dumps(row, sort_keys=True))
    return {'source': SOURCE, 'retrieved_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'records': records, 'documented_quote_configurations': quotes}, payload['data']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, default=ROOT / 'catalog/public-models.json')
    parser.add_argument('--output', type=Path, help='Write reviewed summary here; baseline is not replaced implicitly')
    args = parser.parse_args()
    current, raw = snapshot()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(current, indent=2) + '\n')
    if not args.baseline.exists():
        raise SystemExit('Baseline missing; review a --output summary before committing it')
    previous = json.loads(args.baseline.read_text())
    old = {(r['type'], r['id']): r for r in previous['records']}
    new = {(r['type'], r['id']): r for r in current['records']}
    changes = []
    for key in sorted(old.keys() | new.keys()):
        if old.get(key) == new.get(key):
            continue
        changes.append({'type': key[0], 'id': key[1], 'changes': ['added' if key not in old else 'removed'] if key not in old or key not in new else [k for k in new[key] if old[key].get(k) != new[key][k]]})
    # Inspect real model fields in documented shell/JSON/Python/TypeScript examples.
    known = {r['id'] for r in raw}
    missing = []
    pattern = re.compile(r'''(?:["']model["']\s*:\s*["']|--model\s+|\bmodel\s*=\s*["'])([a-z0-9][a-z0-9_.-]+)''')
    for path in sorted((ROOT / 'skills').rglob('*.md')):
        for model in sorted(set(pattern.findall(path.read_text()))):
            if model in {'model-id', 'your-model-id', 'exact-model-id', 'exact-id', 'model', 'your-model', 'old-model', 'new-model'}:
                continue
            if model not in known:
                missing.append({'file': str(path.relative_to(ROOT)), 'model': model})
    quote_changed = previous.get('documented_quote_configurations') != current['documented_quote_configurations']
    report = {'source': SOURCE, 'retrieved_at': current['retrieved_at'], 'changed_models': changes, 'documented_quote_changed': quote_changed, 'unavailable_example_models': missing}
    print(json.dumps(report, indent=2))
    if changes or quote_changed or missing:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
