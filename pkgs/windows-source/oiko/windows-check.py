"""Static Oiko/TRACT receipts. Neither a PE loader nor a factory probe."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib
from uuid import UUID


# Additional imports require review, not implicit PATH expansion.
SYSTEM = {name + '.dll' for name in (
    'advapi32 bcrypt bcryptprimitives cfgmgr32 comctl32 comdlg32 crypt32 d2d1 '
    'd3d11 dcomp dwmapi dwrite dxgi gdi32 hid imm32 iphlpapi kernel32 ksuser '
    'msimg32 msvcrt ntdll ole32 oleaut32 opengl32 powrprof propsys psapi rpcrt4 '
    'secur32 setupapi shell32 shcore shlwapi user32 userenv usp10 uxtheme '
    'version windowscodecs winmm winspool ws2_32 wtsapi32 xinput1_4'
).split()}


# Exact Windows API-set/COM imports from the audited Rust GNU build.
# No blanket api-ms-win-* exemption: reject new functions until reviewed.
REVIEWED_API_IMPORTS = {
    'api-ms-win-core-synch-l1-2-0.dll': {'WaitOnAddress', 'WakeByAddressAll', 'WakeByAddressSingle'},
    'api-ms-win-core-winrt-error-l1-1-0.dll': {'RoOriginateErrorW'},
    'combase.dll': {'CoCreateFreeThreadedMarshaler', 'CoTaskMemFree'},
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def identities(family, spec):
    oiko = family == 'oiko'
    require(len(spec) == (3 if oiko else 16), 'wrong product count')
    result = {}
    for slug, item in spec.items():
        cid = bytes.fromhex(item['vst3'])
        result[slug] = dict(name=item['name'], clapID=item.get('clap', 'com.mpd.' + slug),
                            vst3Source=cid.hex(), vst3WindowsBytes=UUID(bytes=cid).bytes_le.hex(),
                            module=slug.replace('-', '_'), bundle=item['name'] if oiko else slug)
    for field in ('clapID', 'vst3Source', 'module', 'bundle'):
        require(len({p[field].casefold() for p in result.values()}) == len(result), field)
    return result


def sources(family, spec, root):
    products = identities(family, spec)
    workspace = tomllib.loads((root / 'Cargo.toml').read_text())['workspace']
    members = {}
    for path in workspace['members']:
        manifest = tomllib.loads((root / path / 'Cargo.toml').read_text())
        if 'cdylib' in manifest.get('lib', {}).get('crate-type', []):
            name = manifest['package']['name']
            require(name not in members, name)
            members[name] = root / path
            if name in products:
                version = manifest['package']['version']
                if version == {'workspace': True}:
                    version = workspace['package']['version']
                products[name]['crateVersion'] = version
    require(members.keys() == products.keys(), f'cdylib drift: {members.keys() ^ products.keys()}')
    if family == 'oiko':
        bundles = tomllib.loads((root / 'bundler.toml').read_text())
        require(bundles == {k: {'name': v['bundle']} for k, v in products.items()}, 'bundler drift')
    for slug, p in products.items():
        src = root / spec[slug].get('source', f'{slug}/src/lib.rs')
        require(src.parent.parent == members[slug], slug)
        text = src.read_text()
        vendor, = re.findall(r'^\s*const VENDOR: [^=]+=\s*"([^"]+)";', text, re.M)
        version, = re.findall(r'^\s*const VERSION: [^=]+=\s*([^;]+);', text, re.M)
        p['vendor'] = vendor
        p['version'] = p['crateVersion'] if version == 'env!("CARGO_PKG_VERSION")' else json.loads(version)
        for field, key in [('NAME', 'name'), ('CLAP_ID', 'clapID')]:
            require(re.findall(rf'^\s*const {field}: [^=]+=\s*"([^"]+)";', text, re.M) == [p[key]],
                    f'{slug}: {field}')
        ids = re.findall(r'^\s*const VST3_CLASS_ID: \[u8; 16\] = (.*?);', text, re.M | re.S)
        require(len(ids) == 1, f'{slug}: VST3_CLASS_ID')
        if family == 'oiko':
            cid = bytes(int(i.strip(), 16) for i in ids[0].strip('[]').split(',') if i.strip())
        else:
            cid = ids[0].removeprefix('*b"').removesuffix('"').replace('\\0', '\0').encode('ascii')
        require(cid.hex() == p['vst3Source'], f'{slug}: CID drift')
        exports = [re.findall(rf'^(?:nice|nih)_export_{fmt}!\((\w+)\);', text, re.M)
                   for fmt in ('clap', 'vst3')]
        require(len(exports[0]) == 1 and exports[0] == exports[1], f'{slug}: exports')
    return products


def pe_report(report, runtime=()):
    for marker in ('Format: COFF-x86-64', 'Machine: IMAGE_FILE_MACHINE_AMD64 (0x8664)',
                   'Magic: 0x20B', 'IMAGE_FILE_DLL (0x2000)'):
        require(report.count(marker) == 1, marker)

    def names(kind):
        records = re.findall(rf'^{kind} \{{\n(?:  Ordinal: .*\n)?  Name: (\S+)$', report, re.M)
        if kind != 'Export':
            require(len(records) == report.count(f'\n{kind} {{'), f'unparsed {kind}')
        return sorted(set(records))

    exports, direct, delay = map(names, ('Export', 'Import', 'DelayImport'))
    require(direct, 'missing import table')
    if re.search(r'DelayImportDescriptorRVA: 0x[1-9A-Fa-f]', report):
        require(delay, 'unparsed delay imports')
    require({'clap_entry', 'GetPluginFactory', 'InitDll', 'ExitDll'} <= set(exports), 'exports')
    require('VSTPluginMain' not in exports, 'unexpected VST2')
    for name in direct + delay:
        require(name.lower() in SYSTEM | set(runtime) | REVIEWED_API_IMPORTS.keys(), f'unreviewed import {name}')
    for block in re.findall(r'^(?:Import|DelayImport) \{\n(.*?)^\}', report, re.M | re.S):
        name, = re.findall(r'^  Name: (\S+)$', block, re.M)
        if name.lower() in REVIEWED_API_IMPORTS:
            symbols = re.findall(r'^  Symbol: (\S+) \(\d+\)$', block, re.M)
            require(symbols and len(symbols) == block.count('  Symbol:') and
                    set(symbols) <= REVIEWED_API_IMPORTS[name.lower()], f'unreviewed API symbol {name}: {symbols}')
    flags = re.findall(r'^    (IMAGE_(?:FILE|DLLCHARACTERISTICS|DLL_CHARACTERISTICS)_\w+) ', report, re.M)
    return dict(machine='AMD64', type='PE32+ DLL', characteristics=flags,
                imports=direct, delayImports=delay, exports=exports)


def inspect(path, readobj, runtime):
    report = subprocess.check_output([readobj, '--file-headers', '--coff-imports', '--coff-exports',
                                      str(path)], text=True)
    return dict(sha256=sha(path), **pe_report(report, runtime))


def inventory(root):
    require(root.is_dir() and not root.is_symlink(), root)
    files = set()
    for path in root.rglob('*'):
        require(not path.is_symlink(), path)
        if not path.is_dir():
            require(path.is_file() and path.stat().st_size, path)
            files.add(str(path.relative_to(root)))
    return files


def layout(family, products, out, raw, readobj):
    oiko = family == 'oiko'
    actual = {f for f in inventory(out) if not f.startswith('share/doc/')}
    # Record external dependencies, never stage a runtime with compile products.
    runtime = {'libgcc_s_seh-1.dll', 'libstdc++-6.dll', 'libmcfgthread-2.dll'} if oiko else set()
    files = set()
    for p in products.values():
        base = p['bundle']
        vst3 = f'{base}.vst3/Contents/x86_64-win/{base}.vst3'
        clap = f'{base}.clap'
        p['vst3Path'] = ('VST3/' if oiko else 'host-layout/') + vst3
        p['clapPath'] = ('CLAP/' if oiko else 'host-layout/') + clap
        files.update((p['clapPath'], p['vst3Path']))
    require(files == actual, f'layout drift: {files ^ actual}')
    digests = set()
    for p in products.values():
        base = p['bundle']
        source = raw / (p['module'] + '.dll')
        require(source.is_file() and not source.is_symlink(), source)
        pe = inspect(source, readobj, runtime if base in ('Oiko Weft', 'Oiko Inton') else set())
        require(pe['sha256'] == sha(out / p['vst3Path']) == sha(out / p['clapPath']), base)
        require(pe['sha256'] not in digests, f'duplicate product bytes: {base}')
        digests.add(pe['sha256'])
        p['pe'] = pe
    return dict(products=products, runtime='NOT-SUPPLIED', factory='NOT-TESTED', teardown='NOT-TESTED')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('family', choices=['oiko', 'tract'])
    parser.add_argument('spec', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--source', type=Path)
    mode.add_argument('--out', type=Path)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--readobj')
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    if args.source:
        data = sources(args.family, spec, args.source)
    else:
        require(args.raw and args.readobj, 'missing raw DLLs or llvm-readobj')
        data = layout(args.family, identities(args.family, spec), args.out, args.raw, args.readobj)
    print(json.dumps(data, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
