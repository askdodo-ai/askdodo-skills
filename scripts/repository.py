#!/usr/bin/env python3
"""Generate the public skill index and perform offline package integrity checks."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILES = ('plugin.json', '.claude-plugin/plugin.json', '.codex-plugin/plugin.json', '.cursor-plugin/plugin.json')


def metadata(path):
    text = path.read_text()
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    if not match:
        raise ValueError(f'{path.relative_to(ROOT)}: missing YAML frontmatter')
    fields = {}
    lines = match[1].splitlines()
    for index, line in enumerate(lines):
        item = re.match(r'^(name|description):\s*(.*)$', line)
        if not item:
            continue
        key, value = item.groups()
        if value in ('>', '|', '>-', '|-'):
            value = ' '.join(x.strip() for x in lines[index + 1:] if x.startswith((' ', '\t')))
        elif value.startswith('"'):
            value = json.loads(value)
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        fields[key] = value.strip()
    for key in ('name', 'description'):
        if not fields.get(key):
            raise ValueError(f'{path.relative_to(ROOT)}: missing {key}')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', fields['name']) or len(fields['name']) > 64:
        raise ValueError(f'{path}: invalid skill name')
    if fields['name'] != path.parent.name:
        raise ValueError(f'{path}: name must match directory')
    return fields


def index():
    skills = []
    for path in sorted((ROOT / 'skills').glob('*/SKILL.md')):
        fields = metadata(path)
        skills.append(dict(fields, path=str(path.relative_to(ROOT)), resources=[str(p.relative_to(ROOT)) for p in sorted(path.parent.rglob('*')) if p.is_file() and p != path and '__pycache__' not in p.parts and not p.name.startswith('.') and p.suffix not in ('.pyc', '.pyo')]))
    if not skills:
        raise ValueError('No skills found')
    return {'name': 'askdodo-skills', 'version': (ROOT / 'VERSION').read_text().strip(), 'repository': 'https://github.com/fabledodo/askdodo-skills', 'skills': skills}


def check_links():
    errors = []
    for path in ROOT.rglob('*'):
        if not path.is_file() or path.suffix not in ('.md', '.mdc') or '.git' in path.parts:
            continue
        # Fenced code can contain illustrative links and paths.
        text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
        for target in re.findall(r'!?\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)', text):
            target = target.strip('<>')
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            resolved = (ROOT if target.startswith('/') else path.parent) / unquote(parsed.path.lstrip('/') if target.startswith('/') else parsed.path)
            if not resolved.exists():
                errors.append(f'{path.relative_to(ROOT)}: missing link {target}')
    return errors


def check_manifests():
    errors = []
    version = (ROOT / 'VERSION').read_text().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?', version):
        errors.append('VERSION must use semantic versioning')
    for name in VERSION_FILES:
        data = json.loads((ROOT / name).read_text())
        if data.get('name') != 'askdodo' or data.get('version') != version:
            errors.append(f'{name}: identity/version differs from VERSION')
        for key in ('skills', 'rules', 'logo'):
            values = data.get(key, [])
            for value in [values] if isinstance(values, str) else values:
                if not (ROOT / value).exists():
                    errors.append(f'{name}: missing {key} path {value}')
    claude = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
    codex = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
    if claude['plugins'][0]['source'] != './' or codex['plugins'][0]['source'] != {'source': 'local', 'path': './'}:
        errors.append('marketplace source must resolve to repository root')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('generate', 'check'))
    args = parser.parse_args()
    expected = json.dumps(index(), indent=2, ensure_ascii=False) + '\n'
    target = ROOT / 'skills.json'
    if args.command == 'generate':
        target.write_text(expected)
        print(f'Generated skills.json ({len(json.loads(expected)["skills"])} skills)')
        return
    errors = check_links() + check_manifests()
    indexed = {skill['name'] for skill in json.loads(expected)['skills']}
    readme = (ROOT / 'README.md').read_text()
    listed = set(re.findall(r'\[([a-z0-9-]+)\]\(skills/[^)]+/SKILL\.md\)', readme))
    if indexed != listed:
        errors.append(f'README navigation differs from skills: missing={sorted(indexed-listed)}, extra={sorted(listed-indexed)}')
    if f'<!-- skill-count: {len(indexed)} -->' not in readme:
        errors.append('README skill-count marker is stale')
    if not target.exists() or target.read_text() != expected:
        errors.append('skills.json is stale; run python3 scripts/repository.py generate')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Offline integrity passed ({len(json.loads(expected)["skills"])} skills): metadata, inventory, local links, manifests, versions')


if __name__ == '__main__':
    main()
