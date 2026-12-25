#!/usr/bin/env python3
"""Estimate one audio request from the live public catalog; never submits audio."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

SOURCE = 'https://gateway.askdodo.com/v1/api-models?type=audio'

def number(value):
    n = Decimal(str(value))
    if not n.is_finite() or n < 0:
        raise ValueError('Quantity/rate must be finite and nonnegative')
    return n

def rounded(quantity, rule, expected):
    if rule.get('step_unit') != expected or rule.get('rounding') not in ('ceil', 'floor'):
        raise ValueError('Unsupported billing rule')
    step = number(rule['step'])
    minimum = number(rule['min_steps'])
    if step <= 0 or minimum != minimum.to_integral_value():
        raise ValueError('Invalid billing step/minimum')
    mode = ROUND_CEILING if rule['rounding'] == 'ceil' else ROUND_FLOOR
    return max(minimum, (quantity / step).to_integral_value(rounding=mode)) * step

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--text-file', type=Path, help='UTF-8 TTS text, counted locally; never uploaded')
    g.add_argument('--characters', type=int, help='Unicode code points in one TTS request')
    g.add_argument('--seconds', help='File-header STT duration, requested music duration, or original Seed output duration')
    g.add_argument('--generation', action='store_true', help='One fixed-price generation, no duration promise')
    g.add_argument('--voices', type=int, help='Voice-design count, price estimate only; does not establish an API contract')
    p.add_argument('--async', dest='asynchronous', action='store_true', help='Use published async STT limit')
    a = p.parse_args()
    with urlopen(Request(SOURCE, headers={'User-Agent':'Askdodo-Skills/1.0', 'Accept':'application/json'}), timeout=30) as r:
        rows = json.load(r)['data']
    matches = [r for r in rows if r.get('id') == a.model]
    if len(matches) != 1:
        raise ValueError('No unique model row')
    row = matches[0]; pricing = row['pricing']; rate = number(pricing['price_microusd'])
    billing = pricing['billing']; rule = pricing.get('billing_rule', {})
    reservation = None
    if a.asynchronous and row['capability'] != 'stt':
        raise ValueError('--async only selects STT duration limits')
    if billing == 'per_1k_characters' and pricing.get('unit') == 'microUSD/1k_characters':
        count = len(a.text_file.read_bytes().decode('utf-8')) if a.text_file else a.characters
        if count is None or count <= 0 or count > row['max_input_chars']:
            raise ValueError('Provide nonempty TTS characters/text within max_input_chars; split requests explicitly')
        quantity = Decimal(count); billed = rounded(quantity, rule, 'chars'); fee = rate * billed / 1000
        basis = 'Unicode code points per request'
    elif billing in ('per_audio_minute', 'per_audio_second'):
        if a.seconds is None:
            raise ValueError('Provide --seconds with the correct measured/requested/original basis')
        quantity = number(a.seconds)
        if quantity <= 0:
            raise ValueError('Duration must be positive')
        if billing == 'per_audio_minute':
            if pricing.get('unit') != 'microUSD/minute': raise ValueError('Unexpected unit')
            limit = row.get('async_max_duration_seconds' if a.asynchronous else 'max_duration_seconds')
            if limit is None or quantity > limit: raise ValueError('Duration exceeds published processing-mode limit')
            basis = 'File-header duration including encoder padding'
            divisor = Decimal(60)
        else:
            if pricing.get('unit') != 'microUSD/second': raise ValueError('Unexpected unit')
            duration = row.get('duration_seconds')
            if isinstance(duration, dict):
                if quantity < duration['min'] or quantity > duration['max']: raise ValueError('Requested duration outside published bounds')
                basis = 'Requested duration'
            elif a.model in ('seed-audio-1-0', 'seed-audio-1-5'):
                if quantity > row['max_duration_seconds']: raise ValueError('Original duration above model maximum')
                basis = 'Original output duration before speed adjustment; not a guaranteed requested duration'
                reservation = rate * rounded(number(row['max_duration_seconds']), rule, 'seconds')
            else:
                raise ValueError('Duration basis is not established; no estimate')
            divisor = Decimal(1)
        billed = rounded(quantity, rule, 'seconds'); fee = rate * billed / divisor
    elif billing == 'per_generation' and pricing.get('unit') == 'microUSD/generation' and a.generation:
        quantity = billed = Decimal(1); fee = rate; basis = 'One generation, requested duration unsupported'
    elif billing == 'per_voice' and pricing.get('unit') == 'microUSD/voice' and a.voices is not None and a.voices > 0:
        quantity = Decimal(a.voices); billed = rounded(quantity, rule, 'voices'); fee = rate * billed
        basis = 'Published voice-design price only; request eligibility not validated'
    else:
        raise ValueError('Input does not match a supported published billing method')
    fee = fee.to_integral_value(rounding=ROUND_CEILING)
    result = {'source':SOURCE, 'fetched_utc':datetime.now(timezone.utc).isoformat(), 'model':a.model,
        'quantity':str(quantity), 'billed_quantity':str(billed), 'basis':basis, 'pricing':pricing,
        'usd_total':str(fee / 1000000), 'credits_total':str(fee / 10000),
        'note':'One request only. No upload, generation, price lock, or guarantee of duration/quality. Repeated chunks are rounded separately.'}
    if reservation is not None:
        result['maximum_reservation_usd'] = str(reservation.to_integral_value(rounding=ROUND_CEILING) / 1000000)
    print(json.dumps(result, indent=2))
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as e:
        print('Estimate unavailable: ' + str(e), file=sys.stderr)
        sys.exit(2)
