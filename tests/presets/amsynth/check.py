"""Offline amsynth source and synthetic staging checks. Never load a plugin."""

import argparse
import configparser
import hashlib
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[3] / "pkgs/amsynth"
MANIFEST = PACKAGE / "runtime.tsv"
# Flat release tarball and independently reviewed path/digest list (C order).
RELEASE_SHA256 = "a9a41883b99154e180876eb4a9a3ff8e1fc34ccd5b5999ce18208f551cac4a26"
MANIFEST_SHA256 = "ade74d092f53fdfc0f1b0033fff5ed359f952336c96d37e49ea09d44222c73f6"
RUNTIME_TSV_SHA256 = "2ce2fcb00bf1ae980b0362eefcacc5be26dc9d4eb58e7383f54f84a9a12bba6c"


def check_source(source, expected):
    # Authenticate before parsing. Never extract the release to disk.
    with source.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == RELEASE_SHA256
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:gz") as archive:
            def read(name):
                member = archive.getmember("amsynth-2.0.1/" + name)
                assert member.isfile(), name
                return archive.extractfile(member).read()

            for makefile in ("Makefile.am", "Makefile.in"):
                text = read(makefile).decode().replace("\\\n", " ")
                declared = []
                for group in ("banks", "skinsdefault"):
                    rule = re.search(rf"^dist_{group}_DATA = (.*)$", text, re.MULTILINE)
                    declared.extend(rule[1].split())
                assert sorted(declared) == ["data/" + path for path in expected], makefile
                assert text.count('"$(pkgdatadir)"') == 1
                assert "-DPKGDATADIR='\"$(pkgdatadir)\"'" in text

            banks = records = skin_files = 0
            for path, (digest, size) in expected.items():
                data = read("data/" + path)
                assert len(data) == size, path
                assert hashlib.sha256(data).hexdigest() == digest, path
                if path.startswith("banks/"):
                    assert path.endswith(".bank") and data.startswith(b"amSynth\n"), path
                    count = len(re.findall(rb"^<preset> <name> ", data, re.MULTILINE))
                    assert count == (26 if path == "banks/amsynth_factory.bank" else 128), path
                    banks += 1
                    records += count
                else:
                    assert path.startswith("skins/default/"), path
                    skin_files += 1
            assert (banks, records, skin_files) == (28, 3482, 17)

            layout = configparser.ConfigParser(interpolation=None)
            layout.read_string(read("data/skins/default/layout.ini").decode())
            images = {layout["layout"]["background"]}
            for entry in layout["layout"]["resources"].split(","):
                images.add(layout[entry.strip()]["file"])
            assert {"skins/default/" + name for name in images} == {
                name for name in expected if name.endswith(".png")
            }
            print(f"Release: {banks} banks, {records} records, {len(images)} images + layout; both Makefiles match")


def check_synthetic(names):
    # Exercise the actual build guard with ordinary text, not copies of stock.
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        root = base / "mock output/share/amsynth"
        manifest = base / "synthetic.tsv"
        lines = []
        for name in names:
            leaf = root / name
            leaf.parent.mkdir(parents=True, exist_ok=True)
            data = ("synthetic " + name + "\n").encode()
            leaf.write_bytes(data)
            lines.append(f"{hashlib.sha256(data).hexdigest()}\t{len(data)}\t{name}\n")
        manifest.write_text("".join(lines))

        def check(case, *, accept=False, inventory=manifest):
            result = subprocess.run(
                ["bash", PACKAGE / "check-runtime.sh", inventory, root],
                capture_output=True, text=True, timeout=10,
            )
            assert (result.returncode == 0) == accept, (case, result.stdout, result.stderr)
            print(f"Synthetic {case}: {'accepted' if accept else 'rejected'}")

        check("exact", accept=True)
        digest, size, name = lines[0].split("\t")
        manifest.write_text(f"{digest}\t{int(size) + 1}\t{name}" + "".join(lines[1:]))
        check("wrong byte count")
        manifest.write_text("".join(lines))
        check("non-stock bytes vs real list", inventory=MANIFEST)
        entry = root / "banks/amsynth_factory.bank"
        original = base / "original"
        entry.rename(original)
        check("missing bank")
        entry.write_text("changed")
        check("mutated bank")
        entry.unlink()
        entry.symlink_to(original)
        check("same-byte link")
        entry.unlink()
        original.rename(entry)
        layout = root / "skins/default/layout.ini"
        renamed = layout.with_name("Layout.ini")
        layout.rename(renamed)
        check("wrong case")
        renamed.rename(layout)
        extra = layout.with_name(".extra.xcf")
        extra.touch()
        check("hidden authoring file")
        extra.unlink()
        (root / "skins").rename(base / "indirect")
        (root / "skins").symlink_to(base / "indirect")
        check("indirect skin directory")


def main():
    if not __debug__:
        raise SystemExit("Run without Python optimization; checks require assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="already verified local release tarball")
    args = parser.parse_args()
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == RUNTIME_TSV_SHA256
    expected = {}
    canonical = bytearray()
    for line in MANIFEST.read_text().splitlines():
        digest, size, path = line.split("\t")
        canonical.extend(f"{digest}  {path}\n".encode("ascii"))
        expected[path] = (digest, int(size))
    # Preserve the original independently reviewed path/digest oracle.
    assert hashlib.sha256(canonical).hexdigest() == MANIFEST_SHA256
    assert sum(size for _, size in expected.values()) == 4371744
    assert len(expected) == 45 and list(expected) == sorted(expected)
    if args.source:
        check_source(args.source, expected)
    check_synthetic(expected)


if __name__ == "__main__":
    main()
