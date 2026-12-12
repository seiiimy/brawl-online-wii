"""PC-only file backups. Never delete or overwrite any destination file."""
import hashlib, json, os, re, shutil, tempfile, time
from pathlib import Path
from volumes import verify_volume

BASE=Path(os.getenv("LOCALAPPDATA",Path.home()))/"BrawlWii"/"Backups"
SYSTEM={"system volume information","$recycle.bin"}
CHUNK=512*1024

def check_path(p):
    if p.is_symlink() or p.is_junction() or getattr(p.lstat(),"st_file_attributes",0)&1024:
        raise ValueError(f"Linked item on card. Stop and check {p}")

def files(root,folder=None):
    for p in (folder or root).iterdir():
        if not folder and p.name.casefold() in SYSTEM:
            continue
        check_path(p)
        if p.is_dir():
            yield p,True
            yield from files(root,p)
        elif p.is_file():
            yield p,False
        else:
            raise ValueError(f"Unsupported entry {p}")

def digest(p):
    check_path(p)
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def publish(src,dst,sha,guard):
    if shutil.disk_usage(dst.parent).free<src.stat().st_size+1048576:
        raise OSError(f"Not enough free space on {dst.anchor}. No files were replaced.")
    with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as tmp:
        part=Path(tmp.name)
        try:
            with src.open("rb") as f:
                shutil.copyfileobj(f,tmp,CHUNK)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            if digest(part)!=sha:
                raise OSError("Copy failed verification. Check the drive.")
            guard()
            if os.name=="nt":
                part.rename(dst)
            else:
                os.link(part,dst)
        finally:
            tmp.close()
            guard()
            part.unlink(missing_ok=True)

def separate(root,base):
    if root.is_relative_to(base) or base.is_relative_to(root) or (root==Path(root.anchor) and root.anchor==base.anchor):
        raise ValueError("Choose a separate PC drive for backups.")

def snapshot(root,expected,progress,base=BASE):
    root=Path(root).resolve(strict=True)
    base=base.resolve()
    separate(root,base)
    def guard():
        verify_volume(root,expected)
    guard()
    objects=base/"files"
    objects.mkdir(parents=True,exist_ok=True)
    check_path(objects)
    stem=time.strftime("%Y-%m-%d_%H-%M-%S")+"_"+(root.drive.strip(":") or "card")+"_"+os.urandom(4).hex()
    pending=base/(stem+".partial")
    with pending.open("x",encoding="utf8",newline="\n") as out:
        for i,(p,folder) in enumerate(files(root)):
            guard()
            if not i%32:
                progress(f"Backing up {root.name or root.drive} to PC, {i} items",0,1)
            sha=None
            if not folder:
                sha=digest(p)
                obj=objects/sha
                if obj.exists():
                    if digest(obj)!=sha:
                        raise OSError("Damaged PC backup. Stop before installing.")
                else:
                    publish(p,obj,sha,guard)
            out.write(json.dumps([p.relative_to(root).as_posix(),sha])+"\n")
        out.flush()
        os.fsync(out.fileno())
    guard()
    name=base/(stem+"_"+digest(pending)+".bws")
    pending.rename(name)
    return name

def protect(targets,progress,base=BASE):
    for root,expected in targets:
        verify_volume(root,expected)
    result=[snapshot(root,expected,progress,base) for root,expected in targets]
    for root,expected in targets:
        verify_volume(root,expected)
    return result

def restore(manifest,root,expected,progress,base=BASE):
    root=Path(root).resolve(strict=True)
    base=base.resolve()
    separate(root,base)
    def guard():
        verify_volume(root,expected)
    guard()
    manifest=Path(manifest).resolve(strict=True)
    if manifest.parent!=base or manifest.suffix!=".bws" or manifest.stem.split("_")[-1]!=digest(manifest):
        raise ValueError("Select a verified backup from this PC.")
    objects=base/"files"
    check_path(objects)
    def rows():
        with manifest.open(encoding="utf8") as f:
            for line in f:
                rel,sha=json.loads(line)
                if not isinstance(rel,str) or any(not x or x in (".","..") or x.endswith((" ","."))
                        or "\\" in x or ":" in x or Path(x).is_reserved() for x in rel.split("/")):
                    raise ValueError("Unsafe backup path")
                if sha is not None and not re.fullmatch("[0-9a-f]{64}",sha):
                    raise ValueError("Invalid backup object")
                dst=root/rel
                if not dst.resolve().is_relative_to(root):
                    raise ValueError("Path outside card")
                yield dst,sha
    # Validate the entire plan before writing. A partial restore can resume
    # when the existing bytes still match. Newer versions always win.
    size=count=0
    for dst,sha in rows():
        count+=1
        if count%32==1:
            guard()
            progress(f"Verifying backup, {count} items",0,1)
        if sha is not None and digest(objects/sha)!=sha:
            raise OSError("Backup failed verification")
        if dst.exists():
            check_path(dst)
            if (sha is None and not dst.is_dir()) or (sha is not None and (not dst.is_file() or digest(dst)!=sha)):
                raise ValueError(f"Keeping {dst.name}. Restore to an empty card or folder instead.")
        elif sha is not None:
            size+=(objects/sha).stat().st_size+32768
    if size>shutil.disk_usage(root).free:
        raise OSError("Insufficient space to restore")
    if manifest.stem.split("_")[-1]!=digest(manifest):
        raise ValueError("Backup changed")
    for i,(dst,sha) in enumerate(rows()):
        guard()
        if i%32==0:
            progress("Restoring missing files",i,count)
        if sha is None:
            dst.mkdir(exist_ok=True)
        elif not dst.exists():
            publish(objects/sha,dst,sha,guard)
    guard()
    return count
