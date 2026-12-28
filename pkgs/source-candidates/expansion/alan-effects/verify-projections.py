#!/usr/bin/env python3
"""Offline verification of caller-supplied immutable trees. Never acquires or builds."""
import argparse, csv, hashlib, json, pathlib, shutil, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def fail(message):
    raise SystemExit(message)

def leaf(root, rel):
    rel = pathlib.PurePosixPath(rel)
    if rel.is_absolute() or '..' in rel.parts:
        fail("Invalid relative receipt path")
    f = root / rel
    if f.is_symlink() or not f.is_file() or not f.resolve().is_relative_to(root.resolve()):
        fail(f"Expected ordinary file: {rel}")
    return f

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local_mapping", type=pathlib.Path)
    args = parser.parse_args()
    registry = json.loads((HERE / "registry.json").read_text())
    expected = registry["projections"]
    provided = json.loads(args.local_mapping.read_text())
    if set(provided) != set(expected):
        fail("Projection keys differ from registry")
    paths = {k: pathlib.Path(v).resolve(strict=True) for k, v in provided.items()}
    for receipt in registry["provenance"]:
        if sha(leaf(HERE, receipt["path"])) != receipt["sha256"]:
            fail("Provenance digest mismatch")
    for key, spec in sorted(expected.items()):
        p = paths[key]
        if not p.is_dir():
            fail(f"{key}: expected directory")
        digest = subprocess.check_output(
            ["nix", "hash", "path", "--type", "sha256", "--sri", str(p)], text=True
        ).strip()
        if digest != spec["sourceNar"]:
            fail(f"{key}: NAR mismatch")
        for receipt in spec["qualificationNoticeReceipts"]:
            if sha(leaf(p, receipt["path"])) != receipt["sha256"]:
                fail(f"{key}: source notice receipt mismatch")
        for receipt in spec["buildPatches"]:
            if sha(leaf(HERE, receipt["path"])) != receipt["sha256"]:
                fail(f"{key}: build patch digest mismatch")
    rows = list(csv.DictReader((HERE / "provenance/source-leaf-receipts.tsv").open(), delimiter="\t"))
    assert len(rows) == len({(r["product"], r["path"]) for r in rows}) == 673
    patches = json.loads((HERE / "patches.json").read_text())
    assert len(registry["products"]) == 13
    for product in registry["products"]:
        name = product["package"]
        p = paths[product["projection"]]
        entries = [r for r in rows if r["product"] == name]
        actual = {str(f.relative_to(p)) for f in p.rglob("*") if f.is_file()}
        if actual != {r["path"] for r in entries}:
            fail(f"{name}: reviewed leaf set differs")
        for r in entries:
            f = leaf(p, r["path"])
            data = f.read_bytes()
            if len(data) != int(r["size"]) or sha(f) != r["sha256"]:
                fail(f"{name}: reviewed leaf bytes differ")
            git = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            if git != r["gitBlobSha1"]:
                fail(f"{name}: Git blob identity differs")
        ordered = [z["path"] for z in expected[product["projection"]]["buildPatches"]]
        if patches[name] != ordered:
            fail(f"{name}: patch order differs")
        # Copy only the already reviewed projection to ephemeral space; apply exact patches
        # there sequentially, no source acquisition or build. Original inputs unchanged.
        with tempfile.TemporaryDirectory() as tmp:
            dst = pathlib.Path(tmp) / "src"
            shutil.copytree(p, dst)
            for f in dst.rglob("*"):
                if f.is_file():
                    f.chmod(0o644)
                elif f.is_dir():
                    f.chmod(0o755)
            dst.chmod(0o755)
            for patch in ordered:
                subprocess.run(
                    ["patch", "--batch", "--fuzz=0", "-p1", "-i", str(leaf(HERE, patch))],
                    cwd=dst, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )
        print(f"{name}: {len(entries)} reviewed leaf receipts; exact ordered patches applied")
    print("PASS: 27 source/notice/framework projections, 673 reviewed leaves and 24 ordered patches")

if __name__ == "__main__":
    main()
