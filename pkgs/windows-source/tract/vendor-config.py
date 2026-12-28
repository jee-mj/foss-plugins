"""Render only the locked offline replacements from importCargoLock."""
import json
from pathlib import Path
import sys
import tomllib
from urllib.parse import parse_qsl


def render(lock, config, vendor):
    if config.keys() - {'source', 'net'} or config.get('net', {}) not in ({}, {'offline': True}):
        raise ValueError('source replacements only')
    sources = config['source']
    alias = sources['crates-io']['replace-with']
    if set(sources['crates-io']) != {'replace-with'} or set(sources[alias]) != {'directory'} or not vendor.is_dir():
        raise ValueError('missing directory source')
    # Regenerate only approved replacements. Never copy an alias, helper,
    # runner, registry URL or build override from a supplied config.
    expected = {}
    for p in lock['package']:
        if 'source' not in p:
            continue
        source = p['source']
        if source.startswith('git+'):
            url, _, query = source[4:].split('#')[0].partition('?')
            params = parse_qsl(query, strict_parsing=True)
            if len(params) > 1 or any(key not in {'rev', 'tag', 'branch'} for key, _ in params):
                raise ValueError('unexpected git selector')
            expected[source] = dict(git=url, **dict(params))
    rows = [{k: v for k, v in row.items() if k != 'replace-with'}
            for row in sources.values() if row.get('replace-with') == alias and 'git' in row]
    if len(sources) != len(rows) + 2 or len(rows) != len(expected) or not all(row in rows for row in expected.values()):
        raise ValueError('git source mismatch')
    lines = ['[net]', 'offline = true', '[source.vendored-sources]',
             f'directory = {json.dumps(str(vendor))}', '[source.crates-io]',
             'replace-with = "vendored-sources"']
    for source, row in sorted(expected.items()):
        lines.append(f'[source.{json.dumps(source)}]')
        lines.extend(f'{key} = {json.dumps(value)}' for key, value in row.items())
        lines.append('replace-with = "vendored-sources"')
    return '\n'.join(lines)


if __name__ == '__main__':
    lockfile, settings, directory = map(Path, sys.argv[1:])
    print(render(tomllib.loads(lockfile.read_text()), tomllib.loads(settings.read_text()), directory))
