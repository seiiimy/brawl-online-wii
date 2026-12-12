"""PC-only recovery from a previous backup. No card needed."""
from pathlib import Path
import os, json, re, tempfile, threading, queue
import tkinter as tk
from tkinter import ttk, messagebox
import snapshots

def valid_component(s):
    return (isinstance(s,str) and 0<len(s)<=255 and s not in (".","..")
            and not s.endswith((" ",".")) and not Path(s).is_reserved()
            and not re.search(r'[\x00-\x1f<>:"/\\|?*\ud800-\udfff]',s))

def recover(manifest,progress,base=None):
    base=Path(base or snapshots.BASE).resolve(strict=True)
    manifest=Path(manifest)
    snapshots.check_path(manifest)
    if manifest.resolve(strict=True).parent!=base or manifest.suffix not in (".bws",".partial"):
        raise ValueError("Choose an existing backup on this PC.")
    if manifest.suffix==".bws" and manifest.stem.split("_")[-1]!=snapshots.digest(manifest):
        raise ValueError("Backup list changed. Keep it and try an earlier backup.")
    objects=base/"files"
    snapshots.check_path(objects)
    dest=base.parent/"Recovered"
    dest.mkdir(exist_ok=True)
    snapshots.check_path(dest)
    out=Path(tempfile.mkdtemp(prefix="Recovered-",dir=dest))
    skipped=count=0
    report=out/"Recovery-report.txt"
    root=out/"Files"
    root.mkdir()
    with manifest.open("rb") as f,report.open("x",encoding="utf8") as log:
        log.write("Recovery copy from "+manifest.name+"\n")
        if manifest.suffix==".partial": log.write("INCOMPLETE source. Only listed and verified files can be recovered.\n")
        for i,raw in enumerate(f,1):
            if i%32==1: progress(f"Checking item {i:,}. Recovered {count:,} files.")
            try:
                row=json.loads(raw)
                if type(row)!=list or len(row)!=2: raise ValueError()
                rel,sha=row
                if not isinstance(rel,str) or not all(valid_component(x) for x in rel.split("/")): raise ValueError()
                dst=root/rel
                if not dst.resolve().is_relative_to(root): raise ValueError()
                if sha is None:
                    dst.mkdir(parents=True,exist_ok=True)
                    continue
                if not isinstance(sha,str) or not re.fullmatch("[0-9a-f]{64}",sha): raise ValueError()
                src=objects/sha
                if snapshots.digest(src)!=sha or dst.exists(): raise ValueError()
                dst.parent.mkdir(parents=True,exist_ok=True)
                snapshots.publish(src,dst,sha,lambda:None)
                count+=1
            except (OSError,ValueError,TypeError,RecursionError) as e:
                if getattr(e,"errno",None)==28 or getattr(e,"winerror",None)==112: raise
                skipped+=1
                log.write(f"Skipped line {i} ({type(e).__name__}) "+ascii(raw[:300])+"\n")
        log.write(f"Verified files {count}. Skipped entries {skipped}.\n")
    return out,count,skipped,manifest.suffix==".partial"

def show(root):
    root.title("Brawl Online   /   Recover a PC backup")
    root.configure(bg="#1f1f1f")
    def label(text,size=11):
        w=tk.Label(root,text=text,wraplength=520,justify="left",anchor="w",bg="#1f1f1f",fg="#eeeeee",font=("Segoe UI",size))
        w.pack(fill="x",padx=20,pady=7)
        return w
    label("Recover files on this PC",18)
    label("Leave the SD and USB unplugged. Pick a backup from before the issue. Your files are copied into a new PC folder. The original backup stays intact.")
    base=snapshots.BASE
    entries=sorted([p for p in base.glob("*") if p.suffix in (".bws",".partial")],key=lambda p:(p.suffix==".bws",p.name),reverse=True)
    box=ttk.Combobox(root,state="readonly",width=55,values=[p.name[:22]+("   Backup" if p.suffix==".bws" else "   INCOMPLETE") for p in entries])
    box.pack(padx=20,pady=9,fill="x")
    if entries: box.current(0)
    status=label("Incomplete lists may recover only some files." if entries else "No backup list found in this Windows profile. Keep the original media aside.")
    events=queue.Queue()
    def poll():
        while not events.empty():
            ev,item=events.get()
            if ev=="status": status.configure(text=item)
            else:
                root.protocol("WM_DELETE_WINDOW",root.destroy)
                button.configure(state="normal")
                if ev=="error": status.configure(text=item)
                else:
                    out,n,skipped,partial=item
                    status.configure(text=f"{n:,} verified files copied. {skipped} skipped. "+("Partial recovery. " if skipped or partial else "")+str(out))
                    os.startfile(out)
                return
        root.after(120,poll)
    def go():
        file=entries[box.current()]
        button.configure(state="disabled")
        root.protocol("WM_DELETE_WINDOW",lambda:messagebox.showinfo("Recovery","Wait for the PC copy to finish."))
        def run():
            try: events.put(("done",recover(file,lambda m:events.put(("status",m)))))
            except Exception as exc: events.put(("error",str(exc)))
        threading.Thread(target=run,daemon=True).start()
        root.after(100,poll)
    button=ttk.Button(root,text="Recover to a new PC folder",command=go,state="normal" if entries else "disabled")
    button.pack(padx=20,pady=12,fill="x")
    label("Keep recovered files and reports private. This tool never repairs or writes to the card.",10)
    label("Brawl Online by sarahkittyy    /    Wii port by Hero88go and Seimy",9)

if __name__=="__main__":
    import sys
    root=tk.Tk()
    show(root)
    if "--smoke" in sys.argv: root.after(600,root.destroy)
    root.mainloop()
