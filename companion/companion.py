"""Windows companion for the official Project+ Wii base."""
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from account_window import AccountWindow
from volumes import cards,verify_volume
from card import inspect, prepare, download, PACKS

def main():
    root=tk.Tk()
    root.title("Brawl Online Wii  /  Project+ setup")
    # Sarahkittyy's renderer/styles/theme.ts fallbackPalette, used before
    # the desktop launcher extracts the user's game textures.
    root.configure(bg="#262626")
    style=ttk.Style(root)
    style.theme_use("clam")
    style.configure(".",font=("Segoe UI",10),background="#1f1f1f",foreground="#e9e9e9")
    style.configure("TButton",padding=(12,7),background="#404040",bordercolor="#555555",
                    lightcolor="#404040",darkcolor="#404040")
    style.configure("Primary.TButton",background="#d0d0d0",foreground="#1f1f1f",
                    font=("Segoe UI Semibold",10))
    style.map("TButton",background=[("disabled","#303030"),("active","#565656")],
              foreground=[("disabled","#999999")])
    style.map("Primary.TButton",background=[("disabled","#303030"),("active","#ffffff")],
              foreground=[("disabled","#999999")])
    for kind in ("TCombobox","TEntry"):
        style.configure(kind,padding=6,arrowcolor="#e9e9e9",bordercolor="#555555")
        style.map(kind,fieldbackground=[("readonly","#303030")],
                  foreground=[("readonly","#e9e9e9")],background=[("readonly","#404040")])
    style.configure("Horizontal.TProgressbar",background="#d0d0d0",troughcolor="#303030")
    root.option_add("*TCombobox*Listbox.background","#303030")
    root.option_add("*TCombobox*Listbox.foreground","#e9e9e9")
    root.minsize(610,430)
    panel=tk.Frame(root,bg="#1f1f1f",padx=28,pady=22)
    panel.pack(fill="both",expand=True,padx=12,pady=12)
    def label(value,size=11,color="#e9e9e9"):
        w=tk.Label(panel,text=value,font=("Segoe UI",size),fg=color,bg="#1f1f1f",
                   justify="left",anchor="w",wraplength=555)
        w.pack(fill="x",pady=4)
        return w
    label("BRAWL ONLINE    /    WII SETUP",10,"#b4b4b4")
    label("Brawl Online by Sarahkittyy    /    Wii development by Seimy",10)
    ttk.Separator(panel).pack(fill="x",pady=8)
    label("Prepare Project+ 3.2.1",21)
    label("Installs the official Wii base only. Online play is still in development.",10,"#ffd695")
    path=tk.StringVar()
    edition=tk.StringVar(value="Lite")
    method=tk.StringVar(value="Disc")
    status=label("Select a FAT32 card root or an empty folder on this PC.")
    row=ttk.Frame(panel)
    row.pack(fill="x",pady=6)
    ttk.Entry(row,textvariable=path,state="readonly").pack(side="left",fill="x",expand=True)
    selected=None
    def select_target(folder,expected=None):
        nonlocal selected
        path.set("")
        selected=None
        for button in install_buttons:
            button.configure(state="disabled")
        try:
            folder=Path(folder).resolve(strict=True)
            selected=verify_volume(folder,expected)
            detail=inspect(folder)
            if (folder/"Project+/NETPLAY.GCT").exists():
                raise ValueError(detail)
            if folder.name.lower() in ("apps","project+","private"):
                raise ValueError("Select the card root or an empty staging folder.")
            path.set(str(folder))
            status.configure(text=(selected.label()+"   " if selected else "")+detail)
            for button in install_buttons:
                button.configure(state="normal")
        except (OSError,ValueError) as exc:
            status.configure(text=str(exc))
    def choose():
        folder=filedialog.askdirectory(mustexist=True,title="Choose the card root or a staging folder")
        if folder:
            select_target(folder)
    def detect():
        choices=cards()
        if not choices:
            status.configure(text="No removable cards found. Insert a card and retry or choose a folder.")
            return
        if len(choices)==1:
            item=choices[0][0]
            select_target(item.root,item)
            return
        dialog=tk.Toplevel(root)
        dialog.title("Select your Wii card")
        dialog.transient(root)
        dialog.configure(bg="#1f1f1f")
        ttk.Label(dialog,text="Check the drive letter and free space before choosing.").pack(padx=16,pady=12)
        def pick(item):
            dialog.destroy()
            select_target(item.root,item)
        for item,caption in choices:
            ttk.Button(dialog,text=caption,command=lambda v=item:pick(v)).pack(fill="x",padx=16,pady=4)
        ttk.Button(dialog,text="Cancel",command=dialog.destroy).pack(pady=12)
        dialog.grab_set()
    browse=ttk.Button(row,text="Choose folder...",command=choose)
    browse.pack(side="right")
    find=ttk.Button(row,text="Find SD card",command=detect)
    find.pack(side="right",padx=4)
    opts=tk.Frame(panel,bg="#1f1f1f")
    opts.pack(fill="x")
    combos=[]
    for title,var,choices in [("Edition",edition,["Lite","Full"]),("Launch method",method,["Disc","USB","Hackless (disc)"])]:
        group=ttk.Frame(opts)
        group.pack(side="left",fill="x",expand=True,padx=3)
        ttk.Label(group,text=title).pack(anchor="w",pady=4)
        box=ttk.Combobox(group,values=choices,textvariable=var,state="readonly",width=29)
        box.pack(fill="x")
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
    assets=tk.Frame(panel,bg="#1f1f1f")
    assets.pack(fill="x",pady=4)
    local=ttk.Button(assets,text="Use existing ZIP...",command=locate)
    local.pack(side="right")
    tk.Label(assets,textvariable=source,bg="#1f1f1f",fg="#e9e9e9",wraplength=390).pack(side="left")
    bar=ttk.Progressbar(panel,maximum=100)
    bar.pack(fill="x",pady=10)
    actions=tk.Frame(panel,bg="#1f1f1f")
    actions.pack(fill="x")
    events=queue.Queue()
    def progress(msg,n,total):
        events.put(("progress",msg,int(n*100/max(total,1))))
    def start(write):
        target=Path(path.get())
        kind,mode=edition.get(),method.get()
        expected=selected
        try:
            verify_volume(target,expected)
        except (OSError,ValueError) as exc:
            status.configure(text=str(exc))
            return
        if write and not messagebox.askokcancel("Prepare Project+",
            f"Install missing {kind} files for {mode} in {target}?\nNo formatting or game copying."):
            return
        for item in buttons+combos+[account]:
            item.configure(state="disabled")
        def run():
            try:
                cache=Path(os.getenv("LOCALAPPDATA",Path.home()))/"BrawlWii"/"downloads"
                progress("Opening official release",0,1)
                archive=available.get(kind) or download(cache,kind,lambda n,t:progress("Downloading Project+ "+kind,n,t))
                count=prepare(target,archive,kind,mode.startswith("Hackless"),write,progress,expected)
                if not write and count:
                    msg=f"{count} files missing. Choose Install to add them."
                elif mode.startswith("Hackless"):
                    msg="Base verified. Use the Project+ hackless disc instructions."
                else:
                    msg="Base verified. Open Project+ Launcher in the Homebrew Channel with your "+mode+" game available."
                verify_volume(target,expected)
                if not count or write:
                    if expected and expected.root==target:
                        msg="Safely eject the card. "+msg
                    else:
                        msg="Copy this folder's contents to the root of a FAT32 card. "+msg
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
                for item in buttons+[account]:
                    item.configure(state="normal")
                for item in combos:
                    item.configure(state="readonly")
                root.protocol("WM_DELETE_WINDOW",root.destroy)
                if event=="error":
                    messagebox.showerror("Setup stopped",msg)
                return
        root.after(100,poll)
    account=ttk.Button(actions,text="Account",command=lambda:AccountWindow(root))
    account.pack(side="left")
    def check_panel():
        import console_check as check
        view=tk.Toplevel(root)
        view.title("Brawl Online Wii Check")
        view.configure(bg="#1f1f1f")
        view.transient(root)
        enabled=tk.BooleanVar(value=False)
        def line(text):
            item=tk.Label(view,text=text,wraplength=480,justify="left",anchor="w",
                          fg="#eeeeee",bg="#1f1f1f",font=("Segoe UI",10))
            item.pack(fill="x",padx=18,pady=6)
            return item
        line("Standalone rollback timing test. Does not install crossplay or replace Project+.")
        line("Use the same private network on PC and Wii. Keep this window open while launching Wii Check. Only this PC can supply newer checker builds.")
        result=line("Waiting for console")
        def report(data):
            def show():
                if result.winfo_exists():
                    result.configure(text="Received {count}/120 corrections, {failures} errors. Saved in {}/latest.json".format(check.BASE,**data))
            root.after(0,show)
        try:
            ip=check.address()
            server=check.serve(ip,report)
        except (OSError,ValueError) as exc:
            result.configure(text="Unable to start local link. "+str(exc))
            return
        def close():
            threading.Thread(target=lambda:(server.shutdown(),server.server_close()),daemon=True).start()
            view.destroy()
        view.protocol("WM_DELETE_WINDOW",close)
        line(f"Listening on {ip}  /  TCP {check.PORT}. Allow on private networks only.")
        tk.Checkbutton(view,text="Send timing and error counts to this PC on each launch",
                       variable=enabled,bg="#1f1f1f",fg="#eeeeee",selectcolor="#404040",
                       activebackground="#333333",activeforeground="white").pack(padx=18,pady=4)
        def install():
            if not path.get():
                messagebox.showinfo("Choose card","Select the SD card in the main window first.",parent=view)
                return
            try:
                check.install(Path(path.get()),selected,ip,server.key,enabled.get())
                result.configure(text="Installed. Safely eject the card and open Brawl Online Wii Check in Homebrew Channel. Next time just open this window.")
            except (OSError,ValueError) as exc:
                result.configure(text=str(exc))
        ttk.Button(view,text="Install or pair Wii Check on selected card",command=install).pack(padx=18,pady=12)
    check_button=ttk.Button(actions,text="Wii Check",command=check_panel)
    check_button.pack(side="left",padx=4)
    buttons=[browse,local,find,check_button]
    install_buttons=[]
    for name,write in [("Verify files",False),("Install missing files",True)]:
        b=ttk.Button(actions,text=name,style="Primary.TButton" if write else "TButton",command=lambda w=write:start(w),state="disabled")
        b.pack(side="right",padx=4)
        buttons.append(b)
        install_buttons.append(b)
    import sys
    if "--smoke" in sys.argv:
        def smoke():
            root.update_idletasks()
            if (root.winfo_ismapped() and edition.get()=="Lite" and method.get()=="Disc"
                    and all("disabled" in b.state() for b in install_buttons)):
                import tempfile
                with tempfile.TemporaryDirectory() as folder:
                    select_target(folder)
                    if getattr(sys,"frozen",False):
                        import console_check as check
                        target=check.install(Path(folder),None,"192.168.1.2",bytes(32),False)
                        if not (target/"boot.dol").is_file() or (target/"pair.bin").stat().st_size!=44:
                            os._exit(5)
                    if not path.get() or any("disabled" in b.state() for b in install_buttons):
                        os._exit(3)
                    (Path(folder)/"Project+").mkdir()
                    (Path(folder)/"Project+/NETPLAY.GCT").touch()
                    select_target(folder)
                    if path.get() or not all("disabled" in b.state() for b in install_buttons):
                        os._exit(4)
                view=AccountWindow(root)
                view.withdraw()
                if "Sign in" not in view.actions:
                    os._exit(2)
                view.destroy()
                root.destroy()
            else:
                os._exit(1)
        root.report_callback_exception=lambda *args:os._exit(6)
        root.after(1200,smoke)
    root.mainloop()

if __name__=="__main__":
    main()
