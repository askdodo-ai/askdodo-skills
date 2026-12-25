#!/usr/bin/env python3
"""Compare key route coverage in the public API overview; never calls inference endpoints."""
import argparse
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from public_http import open_public

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, default=ROOT / 'catalog/public-contracts.json')
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text())
    with open_public(baseline['source']) as response:
        text = html.unescape(response.read(4_000_000).decode('utf-8'))
    class Text(HTMLParser):
        def __init__(self):
            super().__init__()
            self.parts = []
        def handle_data(self, data):
            self.parts.append(data)
    page = Text()
    page.feed(text)
    content = ' '.join(page.parts)
    # Compare explicit method/path documentation, including dot-separated
    # relative routes. Normalize only the documented OpenAI base-path alias.
    routes = set()
    for match in re.finditer(r'\b(?:GET|POST|PUT|PATCH|DELETE)\s+(/[A-Za-z0-9_/{}/.-]+(?:\s*·\s*/[A-Za-z0-9_/{}/.-]+)*)', content):
        for route in re.findall(r'/[A-Za-z0-9_/{}/.-]+', match.group(1)):
            route = route.rstrip('.')
            if route.startswith('/api/v1/'):
                route = route[len('/api/v1'):]
            routes.add(route)
    expected = set(baseline['overview_routes'])
    report = {'source': baseline['source'], 'reviewed_at': baseline['reviewed_at'], 'removed_from_overview': sorted(expected - routes), 'added_to_overview': sorted(routes - expected), 'scope': 'Documentation coverage only. No endpoint invocation or full schema compatibility claim.'}
    print(json.dumps(report, indent=2))
    if routes != expected:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
