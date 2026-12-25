#!/usr/bin/env python3
"""Estimate exact published image configurations; public GET only, no generation."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
import sys
from urllib.request import Request, urlopen

SOURCE = 'https://gateway.askdodo.com/v1/api-models?type=image'

def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('must be positive')
    return number

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', required=True)
    p.add_argument('--capability', choices=['t2i', 'i2i'], required=True)
    p.add_argument('--size', required=True)
    p.add_argument('--inputs', type=int, default=0)
    p.add_argument('--jobs', type=positive, default=1)
    a = p.parse_args()
    with urlopen(Request(SOURCE, headers={'User-Agent':'Askdodo-Skills/1.0', 'Accept':'application/json'}), timeout=30) as r:
        rows = json.load(r)['data']
    matches = [r for r in rows if r.get('id') == a.model and r.get('capability') == a.capability and r.get('size') == a.size]
    if len(matches) != 1:
        raise ValueError('No unique exact model+capability+size row; no estimate')
    row = matches[0]
    expected_kind = 'text' if a.capability == 't2i' else 'image'
    if row.get('input_kind') != expected_kind:
        raise ValueError('Unsupported input kind')
    limits = row.get('input_limits', {}).get('image', {})
    minimum = limits.get('min_count', row.get('min_input_images', 1))
    maximum = limits.get('max_count', row.get('max_input_images'))
    if a.capability == 't2i' and a.inputs != 0:
        raise ValueError('Text-only estimate excludes reference images')
    if a.capability == 'i2i' and (maximum is None or not minimum <= a.inputs <= maximum):
        raise ValueError('Input image count outside published bounds')
    pricing = row['pricing']
    if pricing.get('billing') != 'per_image' or pricing.get('unit') != 'microUSD/image' or row.get('output_count') != 1:
        raise ValueError('Only published per-image, one-output rows supported')
    base = Decimal(pricing['price_microusd'])
    extra = Decimal(pricing['extra_input_image_price_microusd'])
    included = row.get('input_image_count')
    if not isinstance(included, int) or included < 0 or a.inputs < included:
        raise ValueError('Published included input count not satisfied')
    if not all(v.is_finite() and v >= 0 for v in [base, extra]):
        raise ValueError('Invalid published rate')
    fee = base + max(0, a.inputs - included) * extra
    print(json.dumps({'source':SOURCE, 'fetched_utc':datetime.now(timezone.utc).isoformat(), 'model':a.model,
        'capability':a.capability, 'size':a.size, 'inputs':a.inputs, 'included_inputs':included,
        'jobs':a.jobs, 'outputs_per_job':1, 'usd_per_job':str(fee / 1000000),
        'usd_total':str(fee * a.jobs / 1000000), 'credits_total':str(fee * a.jobs / 10000),
        'pricing':pricing, 'parameters':row.get('parameters', {}),
        'note':'Published tier and default controls only. File eligibility, nondefault quality, optional services and future price changes are not validated. No generation or price lock.'}, indent=2))
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as e:
        print('Estimate unavailable: ' + str(e), file=sys.stderr)
        sys.exit(2)
