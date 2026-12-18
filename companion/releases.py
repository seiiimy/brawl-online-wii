"""Project+ official Wii release assets. Never redistribute game data."""
from pathlib import Path
import hashlib
import urllib.request
import zipfile
import time

RELEASE="v3.2.1"
BASE="https://github.com/Project-Plus-Development-Team/PPlusReleases/releases/download/"+RELEASE+"/"
PACKS={
    "Lite": ("Project+.v3.2.1.Wii.Lite.zip",1561917280,"1691cc998b1244604e9ff3b0d82ac07111d6e388ffcc618e58d788b7be5012df"),
    "Full": ("Project+.v3.2.1.Wii.zip",1783415433,"3a2e032d02d5ee729af5286592126a8ef0d21113639f0c9f71e43e5a713992a4"),
}
def verify(path,kind):
    _,size,digest=PACKS[kind]
    if path.stat().st_size!=size:
        raise ValueError("Incorrect release size")
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
            raise ValueError("Project+ verification failed. Keep the old installation.")
    if not zipfile.is_zipfile(path):
        raise ValueError("Invalid Project+ archive")
    return path

def download(cache,kind,progress=lambda *_:None):
    name,size,_=PACKS[kind]
    cache.mkdir(exist_ok=True,parents=True)
    path=cache/name
    if path.exists():
        return verify(path,kind)
    part=path.with_suffix(".partial")
    for attempt in range(4):
        n=part.stat().st_size if part.exists() else 0
        if n==size: break
        req=urllib.request.Request(BASE+name.replace("+","%2B"))
        if 0<n<size: req.add_header("Range",f"bytes={n}-")
        try:
            with urllib.request.urlopen(req,timeout=50) as res:
                if res.status==200: n=0
                elif res.status!=206 or not res.headers.get("Content-Range","").startswith(f"bytes {n}-"):
                    raise ValueError("Invalid release download offset")
                with part.open("ab" if n else "wb") as f:
                    while chunk:=res.read(1024*1024):
                        n+=len(chunk)
                        if n>size: raise ValueError("Wrong release")
                        f.write(chunk)
                        progress(n,size)
        except OSError:
            if attempt==3: raise
            time.sleep(2**attempt)
    try:
        verify(part,kind)
    except ValueError:
        if part.stat().st_size==size: part.unlink()
        raise
    part.rename(path)
    return path

if __name__=="__main__":
    import sys
    for k in sys.argv[2:] or PACKS:
        print(download(Path(sys.argv[1]),k),flush=True)
