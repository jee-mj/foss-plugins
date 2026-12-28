"""Inert synthetic filesystem contract. Does not contain or render rhythms."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

helper=Path(__file__).resolve().parents[1]/"pkgs/downspout/drumgen-patterns.py"
spec=importlib.util.spec_from_file_location("dg_resources",helper)
dg=importlib.util.module_from_spec(spec)
spec.loader.exec_module(dg)

class Contract(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.src=self.base/"src"
        self.src.mkdir()
        self.rows={}
        for cat,count in dg.COUNTS.items():
            folder=self.src/cat
            folder.mkdir()
            for i in range(count):
                rel=f"{cat}/marker-{i}.dg-pattern"
                data=f"INERT QA MARKER {rel}".encode()
                (self.src/rel).write_bytes(data)
                self.rows[rel]=(len(data),hashlib.sha256(data).hexdigest())
        self.m=self.base/"manifest.tsv"
        self.m.write_text("".join(f"{rel}\t{n}\t{sha}\n" for rel,(n,sha) in sorted(self.rows.items())))
        self.dest=self.base/"dest"
    def must_refuse(self):
        with self.assertRaises((ValueError,OSError)):
            dg.install(self.src,self.dest,self.rows)
        self.assertFalse(self.dest.exists())
    def test_exact(self):
        self.assertEqual(dg.manifest(self.m),self.rows)
        dg.install(self.src,self.dest,self.rows)
        self.assertEqual(len(dg.validate(self.dest,self.rows)),50)
    def test_missing(self):
        (self.src/"classic/marker-0.dg-pattern").unlink()
        self.must_refuse()
    def test_same_size_mutation(self):
        p=self.src/"classic/marker-0.dg-pattern"
        p.write_bytes(b"x"*p.stat().st_size)
        self.must_refuse()
    def test_extra(self):
        (self.src/"world/extra.dg-pattern").write_bytes(b"x")
        self.must_refuse()
    def test_case_variant(self):
        p=self.src/"classic/marker-0.dg-pattern"
        p.rename(p.with_name("Marker-0.dg-pattern"))
        self.must_refuse()
    def test_symlink_file(self):
        p=self.src/"classic/marker-0.dg-pattern"
        p.unlink()
        p.symlink_to(self.src/"latin/marker-0.dg-pattern")
        self.must_refuse()
    def test_symlink_category(self):
        p=self.src/"classic"
        p.rename(self.base/"classic")
        p.symlink_to(self.base/"classic",target_is_directory=True)
        self.must_refuse()
    def test_cycle(self):
        (self.src/"classic/cycle").symlink_to(self.src,target_is_directory=True)
        self.must_refuse()
    def test_existing_destination(self):
        self.dest.mkdir()
        p=self.dest/"user"
        p.write_bytes(b"user")
        with self.assertRaises(ValueError):
            dg.install(self.src,self.dest,self.rows)
        self.assertEqual(p.read_bytes(),b"user")
    def test_dangling_destination(self):
        self.dest.symlink_to(self.base/"absent")
        with self.assertRaises(ValueError):
            dg.install(self.src,self.dest,self.rows)
        self.assertTrue(self.dest.is_symlink())
    def test_duplicate_path(self):
        first=self.m.read_text().splitlines()[0]
        with self.m.open("a") as f:
            f.write(first+"\n")
        with self.assertRaises(ValueError):
            dg.manifest(self.m)

if __name__=="__main__":
    unittest.main()
