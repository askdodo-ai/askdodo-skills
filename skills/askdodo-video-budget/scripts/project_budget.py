#!/usr/bin/env python3
"""Aggregate explicit sourced USD estimates locally. Does not fetch quotes or create jobs."""
import argparse
from decimal import Decimal, ROUND_CEILING
import json
from pathlib import Path
import sys

def money(value):
    n = Decimal(str(value))
    if not n.is_finite() or n < 0:
        raise ValueError('USD must be finite and nonnegative')
    return n

def count(value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError('Counts must be nonnegative integers')
    return value

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    a = p.parse_args()
    document = json.loads(a.manifest.read_text(encoding='utf-8'))
    cap = money(document['budget_usd']); rows = document['items']
    if not isinstance(rows, list) or not rows:
        raise ValueError('items must be a nonempty list')
    total = Decimal(0); unknown = []; output = []
    for item in rows:
        label = item['label']; jobs = count(item['jobs']); retries = count(item.get('retry_jobs', 0))
        if not label or not item.get('source') or not item.get('conditions') or not item.get('checked_utc'):
            raise ValueError('Every item requires label, source, conditions and checked_utc')
        if item.get('usd_per_job') is None:
            unknown.append(label); output.append({'label':label, 'quote_required':True}); continue
        unit = money(item['usd_per_job'])
        # Each accepted request rounds its microUSD charge upward, before aggregation.
        unit = (unit * 1000000).to_integral_value(rounding=ROUND_CEILING) / 1000000
        subtotal = unit * (jobs + retries); total += subtotal
        output.append({'label':label, 'jobs':jobs, 'retry_jobs':retries, 'usd_per_job':str(unit), 'usd_with_retries':str(subtotal)})
    complete = not unknown
    print(json.dumps({'items':output, 'known_usd_subtotal':str(total), 'budget_usd':str(cap),
        'complete':complete, 'unknown_items':unknown, 'usd_total':str(total) if complete else None,
        'within_budget':total <= cap if complete else None, 'headroom_usd':str(cap-total) if complete else None,
        'note':'Arithmetic of supplied estimates, not verified prices or authorization. Reservations, refunds and settled charges must be tracked separately. Include every paid component; unknown lines prevent a complete total.'}, indent=2))
    return 0 if complete and total <= cap else 2

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError) as e:
        print('Budget unavailable: ' + str(e), file=sys.stderr)
        sys.exit(2)
