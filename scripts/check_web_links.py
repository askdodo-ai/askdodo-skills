#!/usr/bin/env python3
"""Check public documentation links with bounded GET requests (manual/scheduled only)."""
import argparse
import concurrent.futures
import re
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]


def check(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'askdodo-skills-link-check/0.1'})
        with urllib.request.urlopen(req, timeout=25) as response:
            response.read(1024)
        return None
    except (OSError, urllib.error.HTTPError) as exc:
        return f'{url}: {exc}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4, choices=range(1, 9))
    args = parser.parse_args()
    urls = set()
    local_repository_links = 0
    for path in ROOT.rglob('*.md'):
        if '.git' in path.parts:
            continue
        text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
        for url in re.findall(r'\]\((https://[^\s)]+)', text):
            parts = urlsplit(url)
            prefix = '/fabledodo/askdodo-skills/blob/main/'
            if parts.hostname == 'github.com' and parts.path.startswith(prefix):
                local = ROOT / parts.path[len(prefix):]
                if not local.exists():
                    raise SystemExit(f'{path.relative_to(ROOT)}: missing local repository link {url}')
                local_repository_links += 1
                continue
            # Never follow local/private hosts or credential-bearing links.
            if parts.hostname not in {'askdodo.com', 'gateway.askdodo.com', 'developers.openai.com', 'code.claude.com', 'cursor.com', 'github.com', 'agent-plugins.org', 'docs.github.com'} or parts.username or parts.password:
                continue
            urls.add(urlunsplit(parts._replace(fragment='')))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        failures = [result for result in pool.map(check, sorted(urls)) if result]
    print(f'Checked {len(urls)} public documentation links; resolved {local_repository_links} same-repository main-branch links locally')
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main()
