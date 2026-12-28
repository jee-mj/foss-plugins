"""Offline SD1 source oracle; never execute a plug-in or install a real preset."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import struct
import tempfile
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parents[2] / 'pkgs/space-dust-synthesizer'
TABLE = PACKAGE / 'factory-presets.tsv'
TABLE_SHA256 = '9e253a2fef706e23387275b8720e5388163272bf8da8a147b26b39d0de1a022b'
LAYOUT_SHA256 = '93e22bb13164c6cd055754f0e00db226c9177cf668c8f2cda878e7b40e2c142e'
DEFAULTS = {
    'filterKeyTrack': 0, 'filterOversample': 1, 'modFilter1KeyTrack': 0,
    'modFilter2KeyTrack': 0, 'noiseType': 0, 'mpeMode': 0,
    'mpePitchBendRange': 48, 'mpePressureDepth': 100, 'mpeTimbreDepth': 100,
}

spec = importlib.util.spec_from_file_location('factory', PACKAGE / 'factory.py')
factory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(factory)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def f32(value):
    return struct.unpack('f', struct.pack('f', float(value)))[0]


def parameter_ranges(src):
    # Source-only oracle for this literal layout, not a general C++ parser.
    path = src / 'Source/PluginProcessor.cpp'
    require(hashlib.sha256(path.read_bytes()).hexdigest() == LAYOUT_SHA256, 'unreviewed processor')
    text = path.read_text().split('SpaceDustAudioProcessor::createParameterLayout()')[-1]
    fields = re.split(r'std::make_unique<juce::AudioParameter(\w+)>\s*\(\s*'
                      r'juce::ParameterID\{"(\w+)", 1\}, "[^"]*",\s*', text)
    ranges = {}
    for kind, key, args in zip(fields[1::3], fields[2::3], fields[3::3]):
        require(key not in ranges, f'duplicate layout ID: {key}')
        if kind == 'Bool':
            lo, hi = 0, 1
        elif kind == 'Choice':
            choices = re.match(r'juce::StringArray[({](.*?)[)}],\s*\d+\)', args, re.S)
            lo, hi = 0, choices[1].count('"') // 2 - 1
        else:
            require(kind == 'Float', f'unknown type: {kind}')
            bounds = r'\(([-0-9.]+)f?,\s*([-0-9.]+)f?'
            match = re.match(r'juce::NormalisableRange<float>' + bounds, args)
            if not match:
                name = re.escape(args.split(',')[0])
                match = re.search(r'juce::NormalisableRange<float> ' + name + bounds, text)
            lo, hi = map(f32, match.groups())
        ranges[key] = lo, hi, kind != 'Float'
    require(len(ranges) == 206, 'layout count')
    return ranges


def source_oracle(src):
    require(hashlib.sha256(TABLE.read_bytes()).hexdigest() == TABLE_SHA256, 'unreviewed table')
    leaves = factory.manifest(TABLE)
    folder = factory.directory(src, factory.SOURCE)
    factory.verify(folder, leaves, source=True)
    profiles = json.loads((HERE / 'sparse-profiles.json').read_text())
    expected = {}
    for profile in profiles:
        for leaf in profile['files']:
            require(leaf not in expected, f'repeated oracle: {leaf}')
            expected[leaf] = set(profile['absent']), set(profile['valueless'])
    require(expected.keys() == leaves.keys(), 'oracle coverage')
    ranges = parameter_ranges(src)
    counts = Counter()
    missing = valueless = explicit = 0
    for name, (absent, empty) in expected.items():
        data = (folder / name).read_bytes()
        require(data.strip().startswith(b'<?xml ') and data.strip().endswith(b'</PARAMETERS>')
                and data.count(b'<?') == data.count(b'</') == 1 and b'<!' not in data
                and b'\0' not in data and len(data) <= 65536, f'XML envelope: {name}')
        root = ET.fromstring(data)
        require(root.tag == 'PARAMETERS' and root.get('presetName') == Path(name).stem
                and not (root.text or '').strip()
                and set(root.attrib) <= {'presetName', 'cheezeGuyActivated', 'lastActiveTabIndex'}, name)
        values = {}
        for child in root:
            key = child.get('id')
            require(child.tag == 'PARAM' and len(child) == 0 and not child.text
                    and not (child.tail or '').strip() and set(child.attrib) <= {'id', 'value'}
                    and key in ranges and key not in values, name)
            values[key] = child.get('value')
        counts[len(values)] += 1
        require(ranges.keys() - values.keys() == absent, f'absent IDs: {name}')
        require({k for k, v in values.items() if v is None} == empty, f'valueless IDs: {name}')
        missing += len(absent)
        valueless += len(empty)
        explicit += len(values) - len(empty)
        for key, (lo, hi, discrete) in ranges.items():
            value = f32(DEFAULTS[key] if key in absent | empty else values[key])
            require(math.isfinite(value) and lo <= value <= hi and (not discrete or value.is_integer()),
                    f'out of range: {name}: {key}')
    require(counts == {206: 45, 201: 6, 202: 1}, 'ID profile counts')
    require((explicit, missing, valueless) == (10462, 34, 216), 'value coverage')
    print(f'{len(leaves)} exact source leaves, {sum(size for size, _ in leaves.values())} bytes; '
          f'IDs {dict(counts)}; {explicit} explicit, {missing} absent, {valueless} valueless')
    return leaves


def synthetic(tmp):
    # Exercise the actual staging code on throwaway text only. Never copy the
    # real bank out of its source or accept an existing destination directory.
    src, out, table = tmp / 'src', tmp / 'out', tmp / 'table'
    folder = src / factory.SOURCE
    folder.mkdir(parents=True)
    out.mkdir()
    (folder / 'README.md').touch()
    rows = []
    for i in range(52):
        path = folder / f"Example's {i}.sdpreset"
        body = f'fixture {i}'.encode()
        path.write_bytes(body)
        rows.append(f'{hashlib.sha256(body).hexdigest()}\t{len(body)}\t{path.name}\n')
    table.write_text(''.join(rows))
    leaves = factory.manifest(table)
    factory.stage(src, out, leaves)
    factory.verify(out / factory.ROOT, leaves)

    failures = []

    def reject(case, fn, *args):
        try:
            fn(*args)
        except (OSError, ValueError):
            failures.append(case)
        else:
            raise AssertionError(f'accepted: {case}')

    reject('pre-existing destination', factory.stage, src, out, leaves)
    for case, bad in [('short', rows[:-1]), ('duplicate', rows[:-1] + rows[:1]),
                      ('case alias', rows[:-1] + [rows[0].lower()]),
                      ('escape', rows[:-1] + [rows[-1].replace('Example', '../Example')])]:
        table.write_text(''.join(bad))
        reject(case, factory.manifest, table)
    other = tmp / 'other'
    other.mkdir()
    extra = folder / 'extra.sdpreset'
    extra.touch()
    reject('extra source file', factory.stage, src, other, leaves)
    extra.unlink()
    path.write_text('corrupt!!!')  # same length as the last synthetic member
    reject('digest', factory.stage, src, other, leaves)
    path.unlink()
    reject('missing', factory.stage, src, other, leaves)
    path.symlink_to(out / factory.ROOT / path.name)
    reject('linked leaf', factory.stage, src, other, leaves)
    path.unlink()
    path.write_bytes(body)
    moved = folder.rename(tmp / 'moved')
    folder.symlink_to(moved, target_is_directory=True)
    reject('linked source parent', factory.stage, src, other, leaves)
    folder.unlink()
    moved.rename(folder)
    fresh = tmp / 'fresh'
    fresh.mkdir()
    (other / 'share').symlink_to(fresh.absolute(), target_is_directory=True)
    reject('linked destination parent', factory.stage, src, other, leaves)
    require(not list(fresh.iterdir()), 'wrote outside output')
    factory.verify(out / factory.ROOT, leaves)
    print(f'synthetic text only: exact staging passed; {len(failures)} expected rejections')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('pinned_source', type=Path)
    parser.add_argument('--scratch', type=Path, help='explicit scratch parent for synthetic packaging fixtures')
    parser.add_argument('--output', type=Path, help='read-only, after separate target build approval')
    args = parser.parse_args()
    bank = source_oracle(args.pinned_source)
    if args.scratch:
        with tempfile.TemporaryDirectory(dir=args.scratch) as tmp:
            synthetic(Path(tmp))
    if args.output:
        factory.verify(factory.directory(args.output, factory.ROOT), bank)
        print('exact immutable output inventory passed (no discovery/recall claim)')
