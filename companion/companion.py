"""Windows companion for the official Project+ Wii base."""
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from card import inspect, prepare, download, PACKS

def main():
    root=tk.Tk()
    root.title("Brawl Online Wii  /  Project+ setup")
    root.configure(bg="#161825")
    root.minsize(610,430)
    panel=tk.Frame(root,bg="#161825",padx=28,pady=22)
    panel.pack(fill="both",expand=True)
    def label(value,size=11,color="#ebedf9"):
        w=tk.Label(panel,text=value,font=("Segoe UI",size),fg=color,bg="#161825",
                   justify="left",anchor="w",wraplength=555)
        w.pack(fill="x",pady=4)
        return w
    label("BRAWL ONLINE    /    WII    /    PREVIEW",10,"#99acf9")
    label("Prepare Project+ 3.2.1",21)
    label("Installs the official Wii base only. Online play is still in development.",10,"#ffd695")
    path=tk.StringVar()
    edition=tk.StringVar(value="Lite")
    method=tk.StringVar(value="Disc")
    status=label("Select a FAT32 card root or an empty folder on this PC.")
    row=ttk.Frame(panel)
    row.pack(fill="x",pady=6)
    ttk.Entry(row,textvariable=path,state="readonly").pack(side="left",fill="x",expand=True)
    def choose():
        folder=filedialog.askdirectory(mustexist=True,title="Choose the card root or a staging folder")
        if folder:
            path.set(folder)
            status.configure(text=inspect(Path(folder)))
            for button in buttons[1:]:
                button.configure(state="normal")
    browse=ttk.Button(row,text="Choose folder...",command=choose)
    browse.pack(side="right")
    label("Edition                                      Launch method",10)
    opts=tk.Frame(panel,bg="#161825")
    opts.pack(fill="x")
    combos=[]
    for var,choices in [(edition,["Lite","Full"]),(method,["Disc","USB","Hackless (disc)"])]:
        box=ttk.Combobox(opts,values=choices,textvariable=var,state="readonly",width=29)
        box.pack(side="left",padx=(0,16))
        combos.append(box)
    label("Disc and USB use the same Project+ Launcher. Bring your own US Brawl game. Existing files are preserved.",10)
    source=tk.StringVar(value="Download or use verified cache")
    available={}
    def locate():
        name=filedialog.askopenfilename(title="Choose the official Wii ZIP",filetypes=[("Project+ Wii ZIP","*.zip")])
        if not name:
            return
        archive=Path(name)
        for kind,(_,size,_) in PACKS.items():
            if archive.stat().st_size==size:
                available[kind]=archive
                edition.set(kind)
                return
        messagebox.showerror("Wrong archive","Choose an official 3.2.1 Wii Lite or Full ZIP. Desktop releases cannot be used.")
    def update_source(*args):
        selected=available.get(edition.get())
        source.set(selected.name if selected else "Download or use verified cache")
    edition.trace_add("write",update_source)
    assets=tk.Frame(panel,bg="#161825")
    assets.pack(fill="x",pady=4)
    local=ttk.Button(assets,text="Use existing ZIP...",command=locate)
    local.pack(side="right")
    tk.Label(assets,textvariable=source,bg="#161825",fg="#ebedf9",wraplength=390).pack(side="left")
    bar=ttk.Progressbar(panel,maximum=100)
    bar.pack(fill="x",pady=10)
    actions=tk.Frame(panel,bg="#161825")
    actions.pack(fill="x")
    events=queue.Queue()
    def progress(msg,n,total):
        events.put(("progress",msg,int(n*100/max(total,1))))
    def start(write):
        target=Path(path.get())
        kind,mode=edition.get(),method.get()
        if write and not messagebox.askokcancel("Prepare Project+",
            f"Install missing {kind} files for {mode} in {target}?\nNo formatting or game copying."):
            return
        for item in buttons+combos:
            item.configure(state="disabled")
        def run():
            try:
                cache=Path(os.getenv("LOCALAPPDATA",Path.home()))/"BrawlWii"/"downloads"
                progress("Opening official release",0,1)
                archive=available.get(kind) or download(cache,kind,lambda n,t:progress("Downloading Project+ "+kind,n,t))
                count=prepare(target,archive,kind,mode.startswith("Hackless"),write,progress)
                if not write and count:
                    msg=f"{count} files missing. Choose Install to add them."
                elif mode.startswith("Hackless"):
                    msg="Base verified. Use the Project+ hackless disc instructions."
                else:
                    msg="Base verified. Open Project+ Launcher in the Homebrew Channel with your "+mode+" game available."
                events.put(("done",msg,100))
            except Exception as exc:
                events.put(("error",str(exc),0))
        threading.Thread(target=run).start()
        root.protocol("WM_DELETE_WINDOW",lambda:messagebox.showinfo("In progress","Wait for file verification before closing."))
        root.after(100,poll)
    def poll():
        while not events.empty():
            event,msg,pct=events.get()
            status.configure(text=msg)
            bar["value"]=pct
            if event!="progress":
                for item in buttons:
                    item.configure(state="normal")
                for item in combos:
                    item.configure(state="readonly")
                root.protocol("WM_DELETE_WINDOW",root.destroy)
                if event=="error":
                    messagebox.showerror("Setup stopped",msg)
                return
        root.after(100,poll)
    buttons=[browse,local]
    for name,write in [("Verify files",False),("Install missing files",True)]:
        b=ttk.Button(actions,text=name,command=lambda w=write:start(w),state="disabled")
        b.pack(side="right",padx=4)
        buttons.append(b)
    import sys
    if "--smoke" in sys.argv:
        def smoke():
            root.update_idletasks()
            if (root.winfo_ismapped() and edition.get()=="Lite" and method.get()=="Disc"
                    and all("disabled" in b.state() for b in buttons[2:])):
                root.destroy()
            else:
                os._exit(1)
        root.after(1200,smoke)
    root.mainloop()

if __name__=="__main__":
    main()
