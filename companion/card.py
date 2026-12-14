"""Prepare an official Project+ Wii base. Never modify game images."""
import os
from pathlib import Path
import shutil
import tempfile
import time
import zipfile
from volumes import verify_volume
from releases import verify, download, PACKS

def loaders(root):
    return [label for name,label in (("usbloader_gx","USB Loader GX"),("wiiflow","WiiFlow"),
            ("wiiflow_lite","WiiFlow Lite"),("usbloader","USB Loader"))
            if (root/"apps"/name/"boot.dol").is_file()]

def usb_summary(root):
    # File names are only a hint, never proof of a working disc or loader.
    wbfs=root/"wbfs"
    if wbfs.is_dir() and not wbfs.is_symlink() and not wbfs.is_junction():
        for entry in wbfs.iterdir():
            if entry.is_symlink() or entry.is_junction():
                continue
            if entry.is_dir():
                if any((entry/f"RSBE01.{ext}").is_file() for ext in ("wbfs","iso")):
                    return "Found a US Brawl filename in wbfs. Game contents unverified."
            elif entry.name.lower() in ("rsbe01.wbfs","rsbe01.iso"):
                return "Found a US Brawl filename in wbfs. Game contents unverified."
    return "No standard US Brawl filename found in wbfs. USB contents kept unchanged."

def inspect(root):
    if (root/"Project+/NETPLAY.GCT").exists():
        return "Desktop Netplay card. Choose a separate Wii card."
    if (root/"Project+/RSBE01.GCT").exists():
        meta=root/"apps/project+/meta.xml"
        if meta.is_file() and b"<version>3.2.1</version>" in meta.read_bytes():
            return "Wii launcher 3.2.1 detected. Verify files to check edition."
        return "Existing Wii files. Check for conflicts before installing."
    return "No Project+ Wii installation detected."

def check_file(path,entry):
    if path.stat().st_size!=entry.file_size:
        return False
    with path.open("rb") as stream:
        crc=0
        while block:=stream.read(1024*1024):
            crc=zipfile.crc32(block,crc)
        return crc==entry.CRC

def guard_destination(root, path, selected):
    if selected:
        verify_volume(root,selected)
    if not path.resolve().is_relative_to(root):
        raise ValueError("Destination changed. Keep the backup and reselect the SD.")
    for parent in (path,*path.parents):
        if parent==root:
            break
        if parent.is_symlink() or parent.is_junction():
            raise ValueError("Linked destination. Stop and check the original SD.")


def publish_windows(root,part,path,selected,member):
    # Only retry temporary sharing/lock violations. Never replace a late file.
    delays=(0,0.25,0.75,1.5)
    for delay in delays:
        if delay:
            time.sleep(delay)
            guard_destination(root,part,selected)
            if not check_file(part,member):
                raise IOError("Temporary file changed. Recheck the card.")
            guard_destination(root,path,selected)
        try:
            part.rename(path)
            return
        except OSError as exc:
            if getattr(exc,"winerror",None) not in (32,33) or delay==delays[-1]:
                raise

def prepare(root,archive,edition,hackless=False,write=False,progress=lambda *args: None,expected=None,*,app_only=False):
    root=root.resolve(strict=True)
    selected=verify_volume(root,expected)
    if not root.is_dir() or root.name.lower() in ("project+","apps","private"):
        raise ValueError("Select the card root or an empty staging folder.")
    if (root/"Project+/NETPLAY.GCT").exists():
        raise ValueError(inspect(root))
    progress("Verifying official download",0,1)
    with zipfile.ZipFile(verify(archive,edition)) as z:
        entries=[]
        for member in z.infolist():
            if member.is_dir():
                continue
            rel=Path(member.filename.split("/",1)[1])
            if rel.parts[0]=="private" and not hackless:
                continue
            if rel.parts[0] not in ("Project+","apps","private") or ".." in rel.parts:
                raise ValueError("Unexpected release path")
            if app_only and rel.parts[0]=="apps" and (len(rel.parts)<3 or rel.parts[1].lower()!="project+"):
                raise ValueError("Unexpected additional application")
            path=root/rel
            if not path.resolve().is_relative_to(root) or any(
                    p.is_symlink() or p.is_junction() for p in (path,*path.parents) if p!=root):
                raise ValueError(f"Linked path, choose a clean folder. {rel}")
            entries.append((path,member))
        missing=[]
        for i,(path,m) in enumerate(entries):
            if i%40==0:
                progress("Checking card",i,len(entries))
            if path.exists():
                if not path.is_file() or not check_file(path,m):
                    raise ValueError(f"Keep existing {path.relative_to(root)}. Select a clean folder for {edition}.")
            else:
                missing.append((path,m))
        if not write or not missing:
            return len(missing)
        required=sum(m.file_size+32768 for _,m in missing)
        if shutil.disk_usage(root).free<required:
            raise ValueError(f"Free at least {required/1e9:.2f} GB first.")
        # Publish the executable last. A retry resumes at missing files.
        missing.sort(key=lambda pair: pair[0].name=="boot.dol")
        for i,(path,m) in enumerate(missing):
            if i%20==0:
                progress("Installing and checking files",i,len(missing))
            guard_destination(root,path,selected)
            path.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
                part=Path(tmp.name)
                published=False
                try:
                    with z.open(m) as source:
                        shutil.copyfileobj(source,tmp,1024*1024)
                    tmp.flush()
                    os.fsync(tmp.fileno())
                    tmp.close()
                    guard_destination(root,part,selected)
                    if not check_file(part,m):
                        raise IOError(f"Read-back failed for {path}")
                    guard_destination(root,path,selected)
                    if os.name=="nt":
                        publish_windows(root,part,path,selected,m)
                        published=True
                    else:
                        os.link(part,path)
                finally:
                    tmp.close()
                    if not published:
                        # Leave the temporary copy untouched if the original drive is gone.
                        guard_destination(root,part,selected)
                        part.unlink(missing_ok=True)
        return len(missing)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--edition",choices=PACKS,default="Lite")
    p.add_argument("--cache",type=Path,default=Path.home()/".bo-wii")
    p.add_argument("--install",action="store_true")
    p.add_argument("--hackless",action="store_true")
    p.add_argument("--skip-backup",action="store_true",help="Explicitly omit the automatic file backup")
    p.add_argument("--backup-also",type=Path,help="Additional FAT32 drive to back up without installing")
    args=p.parse_args()
    selected=verify_volume(args.folder)
    if args.install and not args.skip_backup:
        import snapshots
        targets=[(args.folder,selected)]
        if args.backup_also:
            targets.append((args.backup_also,verify_volume(args.backup_also)))
        for name in snapshots.protect(targets,lambda *args:None):
            print("Verified backup",name)
    print(inspect(args.folder))
    count=prepare(args.folder,download(args.cache,args.edition),args.edition,args.hackless,args.install,expected=selected)
    print(count,"installed" if args.install else "missing")
