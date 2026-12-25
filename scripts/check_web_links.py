#!/usr/bin/env python3
"""Check public documentation links with bounded GET requests (manual/scheduled only)."""
import argparse
import concurrent.futures
import re
import urllib.error
from pathlib import Path
from public_http import APPROVED_HOSTS, open_public
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]


def check(url):
    try:
        with open_public(url, timeout=25) as response:
            response.read(1024)
        return None
    except (OSError, ValueError, urllib.error.HTTPError) as exc:
        return f'{url}: {exc}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4, choices=range(1, 9))
    args = parser.parse_args()
    urls = set()
    local_repository_links = 0
    authenticated = set()
    for path in ROOT.rglob('*.md'):
        if '.git' in path.parts:
            continue
        text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
        for url in re.findall(r'\]\((https://[^\s)]+)', text):
            parts = urlsplit(url)
            if parts.hostname == 'askdodo.com' and parts.path.rstrip('/') in {'/askdodo-api/keys', '/askdodo-api/usage', '/askdodo-api/connections'}:
                authenticated.add(url)
                continue
            prefixes = ('/askdodo-ai/askdodo-skills/blob/main/', '/askdodo-ai/askdodo-skills/tree/main/')
            prefix = next((value for value in prefixes if parts.path.startswith(value)), None)
            if parts.hostname == 'github.com' and prefix:
                local = ROOT / parts.path[len(prefix):]
                if not local.exists():
                    raise SystemExit(f'{path.relative_to(ROOT)}: missing local repository link {url}')
                local_repository_links += 1
                continue
            if parts.hostname not in APPROVED_HOSTS or parts.username or parts.password:
                raise SystemExit(f'{path.relative_to(ROOT)}: URL needs public-host review before automatic fetch: {url}')
            urls.add(urlunsplit(parts._replace(fragment='')))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        failures = [result for result in pool.map(check, sorted(urls)) if result]
    print(f'Checked {len(urls)} public documentation links; resolved {local_repository_links} same-repository main-branch links locally')
    for url in sorted(authenticated):
        print(f'Skipped authenticated account-management URL: {url}')
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main()
