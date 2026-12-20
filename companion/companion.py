"""Windows companion for the official Project+ Wii base."""
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from account_window import AccountWindow
from volumes import cards,verify_volume
import snapshots
from card import inspect, prepare, download, PACKS, loaders, usb_summary

def main(profile=None):
    root=tk.Tk()
    root.title(profile.title if profile else "Brawl Online Wii  /  Project+ setup")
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
    root.minsize(650,430)
    panel=tk.Frame(root,bg="#1f1f1f",padx=28,pady=22)
    panel.pack(fill="both",expand=True,padx=12,pady=12)
    def label(value,size=11,color="#e9e9e9"):
        w=tk.Label(panel,text=value,font=("Segoe UI",size),fg=color,bg="#1f1f1f",
                   justify="left",anchor="w",wraplength=555)
        w.pack(fill="x",pady=4)
        return w
    label(profile.banner if profile else "BRAWL ONLINE    /    WII SETUP",10,"#b4b4b4")
    label("Brawl Online by sarahkittyy    /    Wii port by Hero88go and Seimy",10)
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
            snapshots.check_card(folder)
            detail=inspect(folder)
            found=loaders(folder)
            if found:
                detail+=" Keeping "+", ".join(found)+" unchanged."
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
    find=ttk.Button(row,text="Find SD / USB",command=detect)
    find.pack(side="right",padx=4)
    opts=tk.Frame(panel,bg="#1f1f1f")
    opts.pack(fill="x")
    combos=[]
    for title,var,choices in [("Edition",edition,["Lite","Full"]),("Launch method",method,profile.methods if profile else ["Disc","USB","Hackless (disc)"])]:
        group=ttk.Frame(opts)
        group.pack(side="left",fill="x",expand=True,padx=3)
        ttk.Label(group,text=title).pack(anchor="w",pady=4)
        box=ttk.Combobox(group,values=choices,textvariable=var,state="readonly",width=29)
        box.pack(fill="x")
        combos.append(box)
    label(profile.help_text if profile else "Project+ uses an SD card for the mod. USB means a configured USB game drive. Setup never formats it or changes loader settings.",10)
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
    safety=ttk.Frame(panel)
    safety.pack(fill="x",pady=3)
    backup=tk.BooleanVar(value=True)
    extra=[]
    def second_drive():
        if extra:
            extra.clear()
            second.configure(text="Add USB or SD backup")
            return
        choice=filedialog.askdirectory(title="Second FAT32 drive or staging folder to back up only")
        if not choice:
            return
        try:
            other=Path(choice).resolve(strict=True)
            volume=verify_volume(other)
            summary=usb_summary(other)
            extra.append((other,volume))
            second.configure(text=f"Remove {other.drive or other.name} backup")
            status.configure(text=f"Backup only for {other}. "+summary)
        except (OSError,ValueError) as exc:
            messagebox.showerror("Choose another drive",str(exc))
    automatic=tk.Checkbutton(safety,text="Back up before writes",variable=backup,
        bg="#1f1f1f",fg="#eeeeee",selectcolor="#404040",activebackground="#333333",activeforeground="white")
    automatic.pack(side="left")
    second=ttk.Button(safety,text="Add USB or SD backup",command=second_drive)
    second.pack(side="left",padx=4)
    def restore_files():
        name=filedialog.askopenfilename(title="Restore missing files to the selected card",
            initialdir=snapshots.BASE,filetypes=[("Verified backup","*.bws")])
        if name:
            start(True,restore=Path(name))
    recover=ttk.Button(safety,text="Restore",command=restore_files)
    recover.pack(side="right")
    save=ttk.Button(safety,text="Back up",command=lambda:start(False,save_only=True))
    save.pack(side="right",padx=3)
    bar=ttk.Progressbar(panel,maximum=100)
    bar.pack(fill="x",pady=10)
    actions=tk.Frame(panel,bg="#1f1f1f")
    actions.pack(fill="x")
    events=queue.Queue()
    def progress(msg,n,total):
        events.put(("progress",msg,int(n*100/max(total,1))))
    busy=False
    def start(write,restore=None,save_only=False,checker=None,live=None):
        nonlocal busy
        if busy:
            return
        if not path.get():
            messagebox.showinfo("Select a drive","Choose the primary FAT32 card or staging folder first.")
            return
        target=Path(path.get())
        kind,mode=edition.get(),method.get()
        expected=selected
        try:
            verify_volume(target,expected)
            snapshots.check_card(target)
        except (OSError,ValueError) as exc:
            status.configure(text=str(exc))
            return
        targets=[(target,expected)]+[(p,v) for p,v in extra if p!=target]
        protect=save_only or (write and backup.get())
        if write or save_only:
            operation=("Back up only" if save_only else "Restore missing files" if restore else
                       "Install or re-pair the timing checker" if checker else f"Add missing {kind} files for {mode}")
            if live is not None:
                operation="Enable live game logs" if live else "Disable live game logs"
            detail=("Back up all accessible files, including private data, from "+
                    " and ".join(str(p) for p,v in targets)+f" to {snapshots.BASE} first."
                    if protect else "BACKUP OFF for both drives. Continue without a recovery copy?")
            if mode=="USB" and not (save_only or checker or restore) and len(targets)==1:
                detail+="\nNo second drive selected. To back up the USB drive too, cancel and choose Add USB or SD backup."
            if not messagebox.askokcancel(operation,f"{operation} on {target}?\n\n{detail}\nNo formatting. Keep the backup private."):
                return
        busy=True
        for item in buttons+combos+[account]:
            item.configure(state="disabled")
        def run():
            try:
                if protect:
                    saved=snapshots.protect(targets,progress)
                    if save_only:
                        events.put(("done",f"Verified {len(saved)} backups in {snapshots.BASE}. Keep the entire folder.",100))
                        return
                if restore:
                    snapshots.restore(restore,target,expected,progress)
                    events.put(("done","Missing files restored. Existing files were kept.",100))
                    return
                if checker:
                    checker(target,expected)
                    message="Checker ready. Eject safely and start Wii Check in Homebrew Channel."
                    if live is not None:
                        message="Game logging enabled. Keep Wii Check open on this PC." if live else "Live game logging disabled."
                    events.put(("done",message,100))
                    return
                cache=Path(os.getenv("LOCALAPPDATA",Path.home()))/"BrawlWii"/"downloads"
                progress("Opening official release",0,1)
                archive=available.get(kind) or download(cache,kind,lambda n,t:progress("Downloading Project+ "+kind,n,t))
                setup=profile.prepare if profile else prepare
                count=setup(target,archive,kind,mode.startswith("Hackless"),write,progress,expected)
                if not write and count:
                    msg=f"{count} files missing. Choose Install to add them."
                elif mode.startswith("Hackless"):
                    msg="Base verified. Use the Project+ hackless disc instructions."
                else:
                    msg=profile.success if profile else "Base verified. Open Project+ Launcher in the Homebrew Channel with your "+mode+" game available."
                    if mode=="USB" and len(targets)>1:
                        verify_volume(*targets[1])
                        msg+=" "+usb_summary(targets[1][0])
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
        nonlocal busy
        while not events.empty():
            event,msg,pct=events.get()
            status.configure(text=msg)
            bar["value"]=pct
            if event!="progress":
                busy=False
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
        line("Check signed Wii updates and test timing. Online play is still experimental.")
        line("The Wii checks for updates online. Keep this window open on the same private network to receive live game logs.")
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
        import live_log, time
        receiver=None
        try:
            receiver=live_log.Receiver(ip,server.key,check.BASE)
        except OSError:
            line("Live logs unavailable. Check whether another window is using UDP 43282.")
        if receiver:
            live_status=line("Waiting for live game logs. Requires a logging-enabled plugin.")
            def refresh_live():
                if not view.winfo_exists(): return
                if receiver.error:
                    live_status.configure(text="Cannot save live logs. Check available PC storage.")
                elif receiver.latest:
                    timestamp,entry=receiver.latest
                    age=int(time.monotonic()-timestamp)
                    state="Live" if age<7 else f"Last update {age}s ago"
                    live_status.configure(text=f"{state}  /  {entry['screen']}  /  {entry['frames']} frames  /  {entry['corrections']} corrections")
                view.after(1000,refresh_live)
            refresh_live()
            def configure_live(on):
                if not path.get():
                    messagebox.showinfo("Choose card","Select the SD card in the main window first.",parent=view)
                    return
                if on and not messagebox.askyesno("Send live game logs to this PC?",
                        f"Save screen, connection state, frame and rollback counts to {receiver.path}. "
                        "No chat, passwords or inputs. Use a trusted private network. Requires the new gameplay plugin.",parent=view,default="no"):
                    return
                start(True,checker=lambda target,expected:live_log.configure(target,expected,ip,server.key,on),live=on)
            row=ttk.Frame(view)
            row.pack(fill="x",padx=18)
            for label,callback in [("Enable live logs",lambda:configure_live(True)),
                                   ("Disable",lambda:configure_live(False)),
                                   ("Open logs",lambda:os.startfile(check.BASE))]:
                ttk.Button(row,text=label,command=callback).pack(side="left",expand=True,fill="x")
        import updates
        game_flag=check.BASE/"enable-game-321"
        game=tk.BooleanVar(value=game_flag.is_file())
        status=line("Checking signed Wii releases...")
        stop=threading.Event()
        wake=threading.Event()
        def monitor():
            while not stop.is_set():
                wake.clear()
                try:
                    updates.refresh(server,game_flag.is_file(),online=False)
                    text=updates.refresh(server,game_flag.is_file())
                except Exception:
                    text="Could not refresh releases. Check the PC connection."
                if not game_flag.is_file(): server.game=None
                if stop.is_set(): return
                root.after(0,lambda t=text:status.configure(text=t) if status.winfo_exists() else None)
                wake.wait(600)
        def toggle_game():
            if game.get():
                if not messagebox.askyesno("Enable game updates on this PC?",
                    "Wii Check can install signed PPOnline modules on compatible paired Project+ 3.2.1 SD cards. Use a backed-up test card. Online matchmaking is not ready. Enable?",parent=view):
                    game.set(False)
                    return
                check.atomic(game_flag,b"321")
            else:
                game_flag.unlink(missing_ok=True)
                server.game=None
            wake.set()
        ttk.Checkbutton(view,text="Receive experimental Wii game updates",variable=game,command=toggle_game).pack(pady=3)
        threading.Thread(target=monitor,daemon=True).start()
        def close():
            stop.set()
            wake.set()
            if receiver: receiver.close()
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
            opted_in=enabled.get()
            start(True,checker=lambda target,expected:check.install(target,expected,ip,server.key,opted_in))
        ttk.Button(view,text="Install or pair Wii Check on selected card",command=install).pack(padx=18,pady=12)
    check_button=ttk.Button(actions,text="Wii Check",command=check_panel)
    if not profile:
        check_button.pack(side="left",padx=4)
    buttons=[browse,local,find,check_button,second,automatic,recover,save]
    install_buttons=[]
    for name,write in [("Verify files",False),("Install missing files",True)]:
        b=ttk.Button(actions,text=name,style="Primary.TButton" if write else "TButton",command=lambda w=write:start(w),state="disabled")
        b.pack(side="right",padx=4)
        buttons.append(b)
        install_buttons.append(b)
    import sys
    if not profile:
        from guided import Guide
        panel.pack_forget()
        guide=Guide(root,panel)
        def back_to_guide():
            if busy: return
            panel.pack_forget()
            guide.shell.pack(fill="both",expand=True)
            guide.home()
        ttk.Button(actions,text="Guide",command=back_to_guide).pack(side="left",padx=3)
    if "--smoke" in sys.argv:
        def smoke():
            root.update_idletasks()
            if (root.winfo_ismapped() and edition.get()=="Lite" and method.get()=="Disc"
                    and all("disabled" in b.state() for b in install_buttons)):
                import tempfile
                if not profile:
                    guide.usb_button.invoke()
                    if not guide.usb or guide.edition.get()!="Lite": os._exit(9)
                    guide.home()
                    guide.more()
                with tempfile.TemporaryDirectory() as folder:
                    select_target(folder)
                    if not backup.get():
                        os._exit(7)
                    if profile and (check_button.winfo_ismapped() or len(combos[1]["values"])!=len(profile.methods)):
                        os._exit(8)
                    if not profile and getattr(sys,"frozen",False):
                        import console_check as check
                        import updates
                        payload=Path(sys._MEIPASS)/"game.bwg"
                        if payload.exists(): updates.verify(payload.read_bytes(),b"BWG1")
                        target=check.install(Path(folder),None,"192.168.1.2",bytes(32),False)
                        signed=Path(sys._MEIPASS)/"checker.bwc"
                        if signed.exists():
                            data=signed.read_bytes()
                            if ((target/"boot.dol").read_bytes()!=data[72:] or
                                (target/"installed.bin").read_bytes()!=data[4:8] or
                                b"<ahb_access/>" not in (target/"meta.xml").read_bytes()):
                                os._exit(9)
                            check.install(Path(folder),None,"192.168.1.2",bytes(32),False)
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
                if not {"Sign in","Use my PC launcher login","Unlink Wii"}.issubset(view.actions):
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
