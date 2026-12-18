"""Brawl Online for Wii: USB-only setup for Windows (no SD card, no Project+ launcher).

Puts everything on the FAT32 USB drive that already holds Brawl (USB:\\wbfs\\...):
  - Project+ 3.2.1 Wii Lite, downloaded from the official release and hash-checked
    (releases.py). Only its Project+ folder is copied; apps\\project+ is not needed.
  - Project+\\RSBE01.GCT with the USB driver (bundled, sha256 68803b76...).
  - apps\\brawl-wii-check: the signed Brawl Online for Wii app, Project+'s loader with the
    USB patch, and meta.xml with <ahb_access/>.
Never touches wbfs, other apps or any SD card. Existing identical files are kept.
  usb_setup.exe            window
  usb_setup.exe --target X:\\ [--archive path]   no window (tests)"""
import ctypes, hashlib, os, shutil, string, sys, tempfile, threading, zipfile
from pathlib import Path
import releases

HERE=Path(getattr(sys,"_MEIPASS",Path(__file__).parent))
FILES=HERE/"usb_files"
APP="apps/brawl-wii-check"
SHA={
    "RSBE01.GCT":"68803b76f9175a74f2e7ed561e509c05e3e410934b32a25c593eceec0ee130f1",
    "loader.dol":"3f14eb507e0b236547a4d261ce633c7d61ac358bec486c5b4c203d3716fa3cc4",
}
META=(b'<?xml version="1.0" encoding="UTF-8"?>\n<app version="1"><name>Brawl Online for Wii</name>'
      b'<coder>Brawl Online by sarahkittyy / Wii port by Hero88go and Seimy</coder><version>%d</version>'
      b'<short_description>Play and update Brawl Online</short_description><ahb_access/></app>\n')

def sha(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def fat32_drives():
    """Removable or fixed FAT32 volumes other than the system drive, Brawl drives first."""
    found=[]
    system=os.environ.get("SystemDrive","C:").upper()
    for letter in string.ascii_uppercase:
        root=f"{letter}:\\"
        if f"{letter}:"==system or not os.path.exists(root): continue
        fs=ctypes.create_unicode_buffer(32)
        name=ctypes.create_unicode_buffer(64)
        if not ctypes.windll.kernel32.GetVolumeInformationW(root,name,64,None,None,None,fs,32): continue
        if fs.value!="FAT32": continue
        found.append((not os.path.isdir(root+"wbfs"),root,name.value))
    return [(root,label) for _,root,label in sorted(found)]

def write_file(path,data):
    """Write through a temp file in the same folder, read back, then replace."""
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".bow-")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        if Path(tmp).read_bytes()!=data: raise OSError(f"Read-back failed for {path.name}")
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def install(root,archive=None,progress=lambda text,n=0,t=0:None):
    root=Path(root)
    if not root.is_dir(): raise ValueError("Choose the USB drive.")
    if (root/"Project+/NETPLAY.GCT").exists(): raise ValueError("This is a Dolphin drive. Choose the Wii USB drive.")
    boot=(FILES/"boot.dol").read_bytes()
    loader=(FILES/"loader.dol").read_bytes()
    gct=(FILES/"RSBE01.GCT").read_bytes()
    if hashlib.sha256(gct).hexdigest()!=SHA["RSBE01.GCT"] or hashlib.sha256(loader).hexdigest()!=SHA["loader.dol"]:
        raise ValueError("Setup files damaged. Download the setup again.")
    version=int((FILES/"version.txt").read_text().strip())
    if archive is None:
        cache=Path(os.environ.get("LOCALAPPDATA",tempfile.gettempdir()))/"BrawlOnlineWii"/"downloads"
        archive=releases.download(cache,"Lite",lambda n,t:progress("Downloading Project+ 3.2.1 Wii Lite",n,t))
    progress("Checking the Project+ download")
    with zipfile.ZipFile(releases.verify(Path(archive),"Lite")) as z:
        members=[]
        for m in z.infolist():
            if m.is_dir(): continue
            rel=Path(m.filename.split("/",1)[1])
            if rel.parts[0]!="Project+" or ".." in rel.parts: continue
            members.append((rel,m))
        need=sum(m.file_size for rel,m in members if not ((root/rel).is_file() and (root/rel).stat().st_size==m.file_size))
        if shutil.disk_usage(root).free<need+16*1024*1024:
            raise ValueError(f"Free at least {(need+16*1024*1024)/1e9:.2f} GB on the USB drive first.")
        for i,(rel,m) in enumerate(members):
            if i%25==0: progress("Copying Project+ to the USB drive",i,len(members))
            dest=root/rel
            if rel.as_posix()=="Project+/RSBE01.GCT": continue
            if dest.is_file() and dest.stat().st_size==m.file_size: continue
            write_file(dest,z.read(m))
    progress("Adding the USB driver and Brawl Online for Wii")
    old=root/"Project+/RSBE01.GCT"
    if old.is_file() and sha(old)!=SHA["RSBE01.GCT"] and not (root/"Project+/RSBE01.GCT.bak").exists():
        shutil.copy2(old,root/"Project+/RSBE01.GCT.bak")
    write_file(old,gct)
    app=root/APP
    write_file(app/"loader.dol",loader)
    write_file(app/"boot.dol",boot)
    write_file(app/"meta.xml",META%version)
    write_file(app/"installed.bin",version.to_bytes(4,"big"))
    lic=FILES/"mbedtls-LICENSE.txt"
    if lic.is_file(): write_file(app/"mbedtls-LICENSE.txt",lic.read_bytes())
    for name,want in (("Project+/RSBE01.GCT",SHA["RSBE01.GCT"]),(APP+"/loader.dol",SHA["loader.dol"])):
        if sha(root/name)!=want: raise OSError(f"Check failed for {name}")
    if hashlib.sha256((app/"boot.dol").read_bytes()).digest()!=hashlib.sha256(boot).digest():
        raise OSError("Check failed for boot.dol")
    return version

def window():
    import tkinter as tk
    from tkinter import ttk, messagebox
    w=tk.Tk(); w.title("Brawl Online for Wii · USB setup"); w.geometry("560x360"); w.configure(bg="#0b2a2e")
    style=dict(bg="#0b2a2e",fg="#eafff6")
    tk.Label(w,text="Brawl Online for Wii",font=("Segoe UI",18,"bold"),**style).pack(pady=(16,2))
    tk.Label(w,text="Everything on your USB drive. No SD card. No Project+ launcher.",font=("Segoe UI",10),**style).pack()
    tk.Label(w,text="Choose the USB drive that has your Brawl game (wbfs folder):",font=("Segoe UI",10),**style).pack(pady=(14,4))
    drives=fat32_drives()
    choice=tk.StringVar(value=drives[0][0] if drives else "")
    box=ttk.Combobox(w,textvariable=choice,state="readonly",width=40,
                     values=[f"{r}  {l}" + ("  (Brawl game found)" if os.path.isdir(r+"wbfs") else "") for r,l in drives])
    if drives: box.current(0)
    box.pack()
    status=tk.Label(w,text="" if drives else "No FAT32 drive found. Plug in the USB drive and reopen.",wraplength=520,font=("Segoe UI",10),**style)
    status.pack(pady=10)
    bar=ttk.Progressbar(w,length=480,mode="determinate"); bar.pack()
    def progress(text,n=0,t=0):
        def ui():
            status.config(text=text)
            bar.config(mode="determinate",maximum=max(t,1),value=n)
        w.after(0,ui)
    def run():
        root=box.get().split()[0] if box.get() else ""
        button.config(state="disabled")
        def work():
            try:
                v=install(root,progress=progress)
                w.after(0,lambda:(status.config(text=f"Done. Brawl Online for Wii v{v} is on {root}."),messagebox.showinfo("Done",
                    "Eject the USB drive safely and plug it into the Wii.\n\n"
                    "Take the SD card out (or leave an empty one in).\n"
                    "Homebrew Channel > Brawl Online for Wii, with internet on.\n"
                    "If it asks, open it once more. Then press A on Start.")))
            except Exception as e:
                w.after(0,lambda e=e:(status.config(text=f"Stopped: {e}"),button.config(state="normal")))
        threading.Thread(target=work,daemon=True).start()
    button=tk.Button(w,text="Install on this USB drive",command=run,font=("Segoe UI",12,"bold"),bg="#7df0c8",fg="#0b2a2e",
                     state="normal" if drives else "disabled")
    button.pack(pady=16)
    tk.Label(w,text="Brawl Online by sarahkittyy  ·  Wii port by Hero88go and Seimy  ·  Project+ by the Project+ Dev Team",
             font=("Segoe UI",8),**style).pack(side="bottom",pady=8)
    w.mainloop()

if __name__=="__main__":
    if "--target" in sys.argv:
        a=sys.argv
        arc=a[a.index("--archive")+1] if "--archive" in a else None
        print("installed v",install(a[a.index("--target")+1],arc,lambda t,n=0,m=0:print(t,n,m) if n%500==0 else None))
    else:
        window()
