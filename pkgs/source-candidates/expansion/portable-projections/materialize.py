#!/usr/bin/env python3
"""Offline positive-leaf materializer; never downloads or accepts symlinks.
A manifest is a reviewed byte-level projection specification, not permission
to acquire or redistribute any input. Caller explicitly supplies local files.
"""
import argparse, hashlib, json, os, pathlib, re, shutil, stat, subprocess
from typing import Any

HEX = re.compile(r"[0-9a-f]{64}")
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
NAR = re.compile(r"sha256-[A-Za-z0-9+/]{43}=")

def relative(path: str) -> str:
    if not isinstance(path,str) or not path or path.startswith("/") or "\\" in path or "\x00" in path or ":" in path:
        raise ValueError("unsafe relative path")
    if any(part in ("",".","..") for part in path.split("/")):
        raise ValueError("unsafe relative path component")
    return path

def validate_manifest(spec: dict[str,Any]) -> None:
    if spec.get("schema")!="approved-local-projection/1" or not KEY.fullmatch(spec.get("projectionId","")):
        raise ValueError("invalid projection identity/schema")
    if not NAR.fullmatch(spec.get("sourceNar","")):
        raise ValueError("invalid source NAR")
    files=spec["files"]; dirs=spec.get("emptyDirs",[])
    names=[relative(r["path"]) for r in files]
    empties=[relative(x) for x in dirs]
    if names!=sorted(names) or empties!=sorted(empties):
        raise ValueError("manifest paths must be canonical sorted")
    if len(set(names+empties))!=len(names+empties):
        raise ValueError("duplicate destination")
    leaves=set(names+empties)
    for leaf in leaves:
        if any("/".join(leaf.split("/")[:i]) in leaves for i in range(1,len(leaf.split("/")))):
            raise ValueError("file/empty-dir path prefix collision")
    for row in files:
        if row.get("disposition")!="approved-local" or not KEY.fullmatch(row.get("inputId","")):
            raise ValueError("input must be positively reviewed and explicitly named")
        if not HEX.fullmatch(row.get("sha256","")) or type(row.get("size")) is not int or row["size"]<0:
            raise ValueError("invalid byte receipt")
        if type(row.get("executable")) is not bool or ("inputExecutable" in row and type(row["inputExecutable"]) is not bool):
            raise ValueError("explicit executable boolean required")
        if not row.get("origin"):
            raise ValueError("origin receipt required")

def absolute_components(path: pathlib.Path):
    raw=str(path)
    if not path.is_absolute() or raw.startswith("//") or any(x in ("",".","..") for x in raw[1:].split("/")):
        raise ValueError("local path must be absolute and lexically safe")
    return raw[1:].split("/")

def open_dir_parts(parts):
    fd=os.open("/", os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:
        for part in parts:
            new=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=fd)
            os.close(fd);fd=new
        return fd
    except BaseException:
        os.close(fd);raise

def open_nofollow(path: pathlib.Path) -> int:
    # Explicit absolute local mapping only, no links (including ancestors).
    parts=absolute_components(path)
    fd=open_dir_parts(parts[:-1])
    try:
        leaf=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,dir_fd=fd)
    finally:
        os.close(fd)
    if not stat.S_ISREG(os.fstat(leaf).st_mode):
        os.close(leaf);raise ValueError("source must be regular file")
    return leaf

def parents(names):
    return {"/".join(n.split("/")[:i]) for n in names for i in range(1,len(n.split("/")))}

def actual_tree(root: pathlib.Path):
    fd=open_dir_parts(absolute_components(root.absolute()));os.close(fd)
    dirs=set();files={}
    for folder,subdirs,names in os.walk(root,followlinks=False):
        for name in subdirs+names:
            p=pathlib.Path(folder)/name; rel=relative(p.relative_to(root).as_posix())
            mode=p.lstat().st_mode
            if stat.S_ISLNK(mode):raise ValueError("symlink rejected")
            if stat.S_ISDIR(mode):dirs.add(rel)
            elif stat.S_ISREG(mode):files[rel]=p
            else:raise ValueError("special node rejected")
    return files,dirs

def hash_file(row, path):
    # Exact bounded byte read; descriptor no-follow and no special nodes.
    fd=open_nofollow(path)
    h=hashlib.sha256(); total=0
    try:
        if os.fstat(fd).st_size!=row["size"]:raise ValueError("source size mismatch")
        while True:
            block=os.read(fd,65536)
            if not block:break
            total+=len(block)
            if total>row["size"]:raise ValueError("source grew during read")
            h.update(block)
        if total!=row["size"] or h.hexdigest()!=row["sha256"]:raise ValueError("source digest mismatch")
    finally:os.close(fd)

def verify(spec,root,canonical=False):
    validate_manifest(spec)
    files,dirs=actual_tree(root)
    wants={row["path"]:row for row in spec["files"]}
    expected_dirs=parents([*wants,*spec.get("emptyDirs",[])])|set(spec.get("emptyDirs",[]))
    if set(files)!=set(wants) or dirs!=expected_dirs:raise ValueError("unexpected/missing tree path")
    for name,row in wants.items():
        mode=stat.S_IMODE(files[name].lstat().st_mode)
        if bool(mode&0o111)!=row["executable"] or (canonical and mode!=(0o755 if row["executable"] else 0o644)):
            raise ValueError("file mode mismatch")
        hash_file(row,files[name].absolute())
    if canonical and any(stat.S_IMODE((root/x).lstat().st_mode)!=0o755 for x in dirs|{""}):
        raise ValueError("directory mode mismatch")
    nar=subprocess.check_output(["nix","hash","path","--sri",str(root)],text=True).strip()
    if nar!=spec["sourceNar"]:raise ValueError("NAR mismatch")
    return nar

def generate(spec,mapping,out):
    validate_manifest(spec)
    if set(mapping)!={r["inputId"] for r in spec["files"]}:raise ValueError("input keys not exact")
    # The output parent must already be an explicit disposable user-owned
    # directory, no direct existing output replacement.
    parts=absolute_components(out.absolute())
    parent_fd=open_dir_parts(parts[:-1])
    try:os.mkdir(parts[-1],mode=0o755,dir_fd=parent_fd)
    finally:os.close(parent_fd)
    out.chmod(0o755)
    try:
        dirs=parents([*(r["path"] for r in spec["files"]),*spec.get("emptyDirs",[])])|set(spec.get("emptyDirs",[]))
        for d in sorted(dirs,key=lambda s:(s.count("/"),s)):
            path=out/d;path.mkdir(mode=0o755);path.chmod(0o755)
        for row in spec["files"]:
            src=pathlib.Path(mapping[row["inputId"]]); fd=open_nofollow(src)
            try:
                info=os.fstat(fd)
                if info.st_size!=row["size"]:raise ValueError("input size mismatch")
                if bool(info.st_mode&0o111)!=row.get("inputExecutable",row["executable"]):raise ValueError("input executable mode mismatch")
                dst=out/row["path"]; h=hashlib.sha256();n=0
                with open(dst,"xb") as output:
                    while True:
                        b=os.read(fd,65536)
                        if not b:break
                        n+=len(b)
                        if n>row["size"]:raise ValueError("input exceeded expected size")
                        h.update(b);output.write(b)
                if n!=row["size"] or h.hexdigest()!=row["sha256"]:raise ValueError("input digest mismatch")
                dst.chmod(0o755 if row["executable"] else 0o644)
            finally:os.close(fd)
        return verify(spec,out.absolute(),canonical=True)
    except BaseException:
        # Only the exclusively created new directory is ours; no preexisting
        # output can reach this cleanup branch.
        shutil.rmtree(out)
        raise

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("manifest",type=pathlib.Path)
    ap.add_argument("output",type=pathlib.Path)
    ap.add_argument("--local-inputs",type=pathlib.Path,help="explicit JSON file mapping logical input IDs to local files")
    a=ap.parse_args()
    spec=json.loads(a.manifest.read_text());out=a.output.absolute()
    nar=generate(spec,json.loads(a.local_inputs.read_text()),out) if a.local_inputs else verify(spec,out)
    print(spec["projectionId"],nar)
if __name__=="__main__":main()
