"""Keep the locked products' notices without importing upstream packaging scripts."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys


def collect(family, metadata, products, docs):
    oiko = family == 'oiko'
    packages = {p['id']: p for p in metadata['packages']}
    deps = {n['id']: n['deps'] for n in metadata['resolve']['nodes']}
    pending = [key for key in metadata['workspace_members'] if packages[key]['name'] in products]
    if len(pending) != len(products):
        raise ValueError('missing notice roots')
    seen = set()
    notices = {}
    supplements = json.loads(Path('licenses/upstream.json').read_text()) if oiko else {}
    while pending:
        key = pending.pop()
        if key in seen:
            continue
        seen.add(key)
        # Oiko includes build dependencies. TRACT ships normal dependencies.
        kinds = (None, 'build') if oiko else (None,)
        pending.extend(d['pkg'] for d in deps[key] if any(k['kind'] in kinds for k in d['dep_kinds']))
        p = packages[key]
        if not p['source']:  # Workspace and in-tree vendor notices are staged by the recipe.
            continue
        name = p['name']
        crate = f"{name}-{p['version']}"
        if Path(crate).name != crate:
            raise ValueError('unsafe crate name')
        root = Path(p['manifest_path']).parent
        paths = root.rglob('*') if oiko else root.iterdir()
        files = {file.relative_to(root): file for file in paths
                 if file.name.lower().startswith(('license', 'licence', 'copying', 'copyright',
                                                  'notice', 'unlicense', 'authors', 'ofl.txt', 'ufl.txt'))
                 and file.suffix not in ('.rs', '.py', '.sh') and file.is_file()}
        if p['license_file']:
            path = root / p['license_file']
            if '..' in Path(p['license_file']).parts or path.is_absolute() and not path.is_relative_to(root):
                raise ValueError(f'{crate}: non-local notice')
            files[path.relative_to(root)] = path
        if not files and name == 'nih_plug_derive':
            # importCargoLock vendors the sibling crates into separate store paths.
            nih, = (v for v in packages.values() if v['name'] == 'nih_plug' and v['source'] == p['source'])
            files[Path('LICENSE')] = Path(nih['manifest_path']).with_name('LICENSE')
        if not files and oiko:
            for row in supplements.get(crate, []):
                file = Path(row['path'])
                if file.is_absolute() or '..' in file.parts or file.is_symlink() or any(d.is_symlink() for d in file.parents):
                    raise ValueError('non-local supplement')
                if sha256(file.read_bytes()).hexdigest() != row['sha256']:
                    raise ValueError(file)
                files[Path(file.name)] = file
        if not files and not oiko and crate == 'winapi-x86_64-pc-windows-gnu-0.4.0':
            # This import-library crate excludes licence files from its archive.
            # The pinned winapi parent in the same repository carries both notices.
            parents = [v for v in packages.values()
                       if v['name'] == 'winapi' and v['version'] == '0.3.9'
                       and v['repository'] == p['repository'] == 'https://github.com/retep998/winapi-rs'
                       and v['license'] == p['license'] == 'MIT/Apache-2.0'
                       and v['source'] == p['source'] and any(d['pkg'] == key for d in deps[v['id']])]
            if len(parents) != 1:
                raise ValueError(f'{crate}: unverified parent notice')
            parent = Path(parents[0]['manifest_path']).parent
            files = {Path(n): parent / n for n in ('LICENSE-MIT', 'LICENSE-APACHE')}
        if not files and not oiko:
            base = 'objc2' if p['repository'] == 'https://github.com/madsmtm/objc2' else name
            files = {Path(f.name): f for f in Path('licenses/cargo-upstream').glob(f'{base}.*')}
        if not files or crate in notices:
            raise ValueError(f'missing or ambiguous notices: {crate}')
        if crate == 'vst3-0.3.0' and not {'LICENSE-MIT', 'LICENSE-APACHE'} <= {f.name for f in files}:
            raise ValueError('missing VST3 binding notices')
        for rel, file in files.items():
            if file.is_symlink() or not file.is_file() or not file.stat().st_size:
                raise ValueError(file)
            dest = docs / 'licenses' / 'cargo' / crate / rel
            if dest.is_symlink() or any(d.is_symlink() for d in dest.parents):
                raise ValueError('linked notice destination')
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, dest)
        notices[crate] = {'license': p['license'], 'source': p['source'], 'files': sorted(map(str, files))}
    (docs / 'dependency-licenses.json').write_text(json.dumps(notices, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    group, manifest, dest = sys.argv[1:]
    collect(group, json.load(sys.stdin), json.loads(Path(manifest).read_text()), Path(dest))
