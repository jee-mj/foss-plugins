"""Static compatibility tests: synthetic headers only, no plug-in execution."""
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/compatibility.py"
SPEC = importlib.util.spec_from_file_location("compatibility", SCRIPT)
COMPAT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPAT)


def header(machine=62, kind=3):
    value = bytearray(64)
    value[:7] = b"\x7fELF\x02\x01\x01"
    struct.pack_into("<HHI", value, 16, kind, machine, 1)
    return bytes(value)


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def file(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def test_vst3_native_layout_only(self):
        self.file("lib/vst3/Example.vst3/Contents/x86_64-linux/Example.so", header())
        result = COMPAT.inspect_layout(self.root, "vst3")
        self.assertEqual(result["status"], "layout-and-elf-header-pass")
        self.assertFalse(result["identityVerified"])
        self.assertFalse(result["runtimeVerified"])

    def test_pe_and_wrong_architecture_rejected(self):
        path = self.file("lib/clap/example.clap", b"MZ" + b"\x00" * 64)
        with self.assertRaisesRegex(COMPAT.LayoutError, "not a little-endian ELF64"):
            COMPAT.inspect_layout(self.root, "clap")
        path.write_bytes(header(machine=183))
        with self.assertRaisesRegex(COMPAT.LayoutError, "unexpected ELF architecture"):
            COMPAT.inspect_layout(self.root, "clap")

    def test_lv2_missing_manifest_and_symlink_rejected(self):
        path = self.file("lib/lv2/example.lv2/example.so", header())
        with self.assertRaises(FileNotFoundError):
            COMPAT.inspect_layout(self.root, "lv2")
        self.file("lib/lv2/example.lv2/manifest.ttl", b"")
        self.assertEqual(len(COMPAT.inspect_layout(self.root, "lv2")["modules"]), 1)
        path.unlink()
        path.symlink_to("/etc/passwd")
        with self.assertRaisesRegex(COMPAT.LayoutError, "indirect entry"):
            COMPAT.inspect_layout(self.root, "lv2")

    def test_vst3_indirect_bundle_rejected(self):
        base = self.root / "lib/vst3"
        base.mkdir(parents=True)
        (base / "example.vst3").symlink_to("/etc")
        with self.assertRaisesRegex(COMPAT.LayoutError, "indirect entry"):
            COMPAT.inspect_layout(self.root, "vst3")

    def test_non_store_output_rejected(self):
        with self.assertRaisesRegex(COMPAT.LayoutError, "direct Nix store output"):
            COMPAT.resolve_output(str(self.root))

    def test_standalone_wrapper_not_executed(self):
        path = self.file("bin/example", b"#!/bin/sh\nexit 1\n")
        path.chmod(0o755)
        with self.assertRaises(COMPAT.LayoutError):
            COMPAT.inspect_layout(self.root, "standalone")


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.metadata = {
            "supportedPlatforms": ["x86_64-linux"], "catalogueEntryCount": 104,
            "dayZeroProductCount": 43, "dayZeroFormatIdentityCount": 52,
            "selectors": [
                {"name": "native", "available": True, "formats": ["vst3"]},
                {"name": "held", "available": False, "formats": None},
                {"name": "stock-k3", "available": False, "aliases": ["openam-k3"], "formats": ["vst3"]},
            ],
        }

    def check(self, selector, fmt, expected, status, host="x86_64-linux"):
        args = COMPAT.make_parser().parse_args(["--selector", selector, "--format", fmt])
        report, result = COMPAT.report(self.metadata, args, host)
        self.assertEqual(report["result"], expected)
        self.assertEqual(result, status)

    def test_eligible_and_wrong_format(self):
        self.check("native", "vst3", "recipe-eligible", 0)
        self.check("native", "clap", "format-not-offered-by-recipe", 2)

    def test_held_and_stock_alias_not_admitted(self):
        self.check("held", "vst3", "not-offered-with-current-selection", 2)
        self.check("openam-k3", "vst3", "not-offered-with-current-selection", 2)

    def test_architecture_and_unknown_selector(self):
        self.check("native", "vst3", "unsupported-host-platform", 2, host="aarch64-linux")
        self.check("missing", "vst3", "unknown-selector", 2)


if __name__ == "__main__":
    unittest.main()
