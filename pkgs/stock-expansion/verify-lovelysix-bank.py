#!/usr/bin/env python3
"""Check explicitly supplied publisher preset files; no network or playback."""
import hashlib,json,pathlib,stat,sys
root=pathlib.Path(sys.argv[1])
spec=json.loads(pathlib.Path(sys.argv[2]).read_text())
assert len(spec)==96 and root.is_dir() and not root.is_symlink()
assert {x.name for x in root.iterdir()}==set(spec)
for name,x in spec.items():
    f=root/name
    assert stat.S_ISREG(f.lstat().st_mode)
    b=f.read_bytes()
    assert len(b)==x["bytes"]
    assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==x["gitBlob"]
    assert hashlib.sha256(b).hexdigest()==x["sha256"]
    assert isinstance(json.loads(b),dict)
print("96 exact authorized local factory files verified")
