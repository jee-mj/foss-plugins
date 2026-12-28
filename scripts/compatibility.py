#!/usr/bin/env python3
"""Static, read-only compatibility reporting. Never loads plug-in code."""
import argparse
import json
from pathlib import Path
import platform
import re
import stat
import struct
import sys

PLUGIN_FORMATS = ("vst3", "lv2", "clap", "vst2", "dssi", "standalone")
DIRECTORIES = {"vst3": "lib/vst3", "lv2": "lib/lv2", "clap": "lib/clap",
               "vst2": "lib/vst", "dssi": "lib/dssi", "standalone": "bin"}
LIMIT = 4096
DISCLAIMER = (
    "Recipe eligibility is not a successful build, audio test, editor/DAW audition, "
    "state recall, licensing clearance, or Windows/Wine compatibility. Output inspection "
    "checks only local layout and native ELF headers; it does not identify a product/version, "
    "resolve dependencies, load plug-ins or scan a DAW."
)


class LayoutError(ValueError):
    pass


def machine():
    name = platform.machine().lower()
    arch = {"amd64": "x86_64", "arm64": "aarch64"}.get(name, name)
    return f"{arch}-{platform.system().lower()}"


def ordinary(path, root, kind):
    # The root is a supplied, immutable store output. Do not follow indirect
    # entries or inspect a path escaping it, even into another store output.
    if not path.is_relative_to(root):
        raise LayoutError("inspection path escapes the supplied output")
    cur = root
    for part in path.relative_to(root).parts:
        cur = cur / part
        info = cur.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise LayoutError(f"indirect entry: {cur.relative_to(root)}")
    check = stat.S_ISDIR if kind == "directory" else stat.S_ISREG
    if not check(path.lstat().st_mode):
        raise LayoutError(f"expected {kind}: {path.relative_to(root)}")
    return path


def direct_entries(path, root, suffix=None):
    ordinary(path, root, "directory")
    entries = []
    for i, child in enumerate(path.iterdir()):
        if i >= LIMIT:
            raise LayoutError("too many entries to inspect safely")
        if suffix is None or child.name.endswith(suffix):
            entries.append(child)
    return sorted(entries)


def elf(path, root, standalone=False):
    ordinary(path, root, "file")
    with path.open("rb") as file:
        header = file.read(64)
    if len(header) != 64 or header[:4] != b"\x7fELF" or header[4:7] != bytes((2, 1, 1)):
        raise LayoutError(f"not a little-endian ELF64 object: {path.relative_to(root)}")
    e_type, e_machine, e_version = struct.unpack_from("<HHI", header, 16)
    if e_machine != 62 or e_version != 1 or e_type not in ((2, 3) if standalone else (3,)):
        raise LayoutError(f"unexpected ELF architecture/type: {path.relative_to(root)}")
    return str(path.relative_to(root))


def inspect_layout(root, fmt):
    """Inspect only one explicit format directory. No arbitrary recursion."""
    base = root / DIRECTORIES[fmt]
    binaries = []
    if fmt == "vst3":
        for bundle in direct_entries(base, root, ".vst3"):
            ordinary(bundle, root, "directory")
            modules = direct_entries(bundle / "Contents/x86_64-linux", root, ".so")
            if not modules:
                raise LayoutError(f"missing native VST3 module: {bundle.name}")
            if len(binaries) + len(modules) > LIMIT:
                raise LayoutError("too many artifacts to inspect safely")
            binaries.extend(elf(path, root) for path in modules)
    elif fmt == "lv2":
        for bundle in direct_entries(base, root, ".lv2"):
            ordinary(bundle, root, "directory")
            ordinary(bundle / "manifest.ttl", root, "file")
            modules = direct_entries(bundle, root, ".so")
            if not modules:
                raise LayoutError(f"missing direct native LV2 module: {bundle.name}")
            if len(binaries) + len(modules) > LIMIT:
                raise LayoutError("too many artifacts to inspect safely")
            binaries.extend(elf(path, root) for path in modules)
    elif fmt == "standalone":
        for path in direct_entries(base, root):
            ordinary(path, root, "file")
            if not path.lstat().st_mode & 0o111:
                raise LayoutError(f"not executable: {path.relative_to(root)}")
            # A wrapper script is not inspected or executed. Only native ELF
            # executables qualify this intentionally narrow optional check.
            binaries.append(elf(path, root, standalone=True))
    else:
        suffix = ".clap" if fmt == "clap" else ".so"
        binaries.extend(elf(path, root) for path in direct_entries(base, root, suffix))
    if not binaries:
        raise LayoutError(f"no native {fmt} artifacts in {DIRECTORIES[fmt]}")
    if len(binaries) > LIMIT:
        raise LayoutError("too many artifacts to inspect safely")
    return {"status": "layout-and-elf-header-pass", "modules": binaries,
            "identityVerified": False, "runtimeVerified": False}


def resolve_output(value):
    root = Path(value).resolve(strict=True)
    if root.parent != Path("/nix/store") or not re.fullmatch(
            r"[0-9a-df-np-sv-z]{32}-[a-zA-Z0-9+._?=-]+", root.name):
        raise LayoutError("output must resolve to a direct Nix store output")
    ordinary(root, root, "directory")
    return root


def make_parser():
    parser = argparse.ArgumentParser(
        prog="foss-plugins-compatibility",
        description="Inspect source-recipe eligibility and an optional local native output. No plug-in execution.",
        epilog=("Examples: --list | --selector instawidth --format vst3 | "
                "--selector instawidth --format vst3 --output ./result --json"))
    parser.add_argument("--list", action="store_true", help="list available, gated and source-only choices (default)")
    parser.add_argument("--selector", help="exact package selector or source-candidate ID")
    parser.add_argument("--format", choices=PLUGIN_FORMATS, help="format your DAW accepts")
    parser.add_argument("--output", help="optional already-built Nix store output or result link; no building")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    return parser


def report(metadata, args, host):
    platform_ok = host in metadata["supportedPlatforms"]
    data = {"host": host, "supportedPlatform": platform_ok,
            "supportedPlatforms": metadata["supportedPlatforms"],
            "catalogueEntryCount": metadata["catalogueEntryCount"],
            "dayZeroProductCount": metadata["dayZeroProductCount"],
            "dayZeroFormatIdentityCount": metadata["dayZeroFormatIdentityCount"],
            "limitations": DISCLAIMER}
    if args.selector is None:
        data["selectors"] = metadata["selectors"]
        return data, 0 if platform_ok else 2
    row = next((item for item in metadata["selectors"] if item["name"] == args.selector or args.selector in item.get("aliases", [])), None)
    if row is None:
        data.update(selector=args.selector, result="unknown-selector")
        return data, 2
    data["selector"] = row
    data["requestedFormat"] = args.format
    if not platform_ok:
        data["result"] = "unsupported-host-platform"
    elif not row["available"]:
        data["result"] = "not-offered-with-current-selection"
    elif args.format and (row["formats"] is None or args.format not in row["formats"]):
        data["result"] = "format-not-offered-by-recipe"
    else:
        data["result"] = "recipe-eligible"
        if args.output:
            try:
                root = resolve_output(args.output)
                data["outputInspection"] = inspect_layout(root, args.format)
            except (OSError, ValueError) as error:
                data["outputInspection"] = {"status": "not-verified", "reason": str(error),
                                            "identityVerified": False, "runtimeVerified": False}
                return data, 1
        return data, 0
    return data, 2


def render(data):
    print("FOSS-Plugins compatibility (read-only)")
    print(f"Host: {data['host']} | supported recipe platform: {data['supportedPlatform']}")
    if "selectors" in data:
        for row in data["selectors"]:
            formats = ", ".join(row["formats"]) if row["formats"] else "not established"
            version = row["version"] or "not established"
            state = "selectable" if row["available"] else "not selectable"
            label = row['name']
            if row.get("displayName") and row["displayName"] != label:
                label += f" ({row['displayName']})"
            print(f"{label:<48} {version:<26} {formats:<34} {row['status']} ({state})")
        print(f"Day-zero source review: {data['dayZeroProductCount']} products / {data['dayZeroFormatIdentityCount']} format identities; not public admissions.")
        print(f"Discovery catalogue: {data['catalogueEntryCount']} records; not all have recipes.")
    else:
        row = data["selector"]
        print(f"Selector: {row['name'] if isinstance(row, dict) else row}")
        print(f"Result: {data['result']}")
        if isinstance(row, dict):
            print(f"Version: {row['version'] or 'not established'} | declared formats: "
                  f"{', '.join(row['formats']) if row['formats'] else 'not established'}")
            if row.get("displayName"):
                print(f"Product: {row['displayName']}")
            if row.get("packageAttrs"):
                print("Caller package attributes: " + ", ".join(f"{k}={v}" for k, v in row["packageAttrs"].items()))
            if row.get("reason"):
                print(row["reason"])
        if data.get("requestedFormat"):
            print(f"Requested DAW format: {data['requestedFormat']}")
        if "outputInspection" in data:
            inspection = data["outputInspection"]
            print(f"Output inspection: {inspection['status']}")
            for module in inspection.get("modules", []):
                print(f"  {module}")
            if inspection.get("reason"):
                print(f"  {inspection['reason']}")
    print(data["limitations"])


def main(metadata_path, argv):
    parser = make_parser()
    args = parser.parse_args(argv)
    if args.list and args.selector:
        parser.error("--list and --selector are mutually exclusive")
    if (args.format or args.output) and not args.selector:
        parser.error("--format and --output require --selector")
    if args.output and not args.format:
        parser.error("--output requires --format")
    metadata = json.loads(Path(metadata_path).read_text())
    data, status = report(metadata, args, machine())
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
    else:
        render(data)
    return status


if __name__ == "__main__":
    # Immutable metadata chosen by the Nix app, not a user-facing argument.
    sys.exit(main(sys.argv[1], sys.argv[2:]))
