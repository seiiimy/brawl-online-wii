"""One-window Wii installation and subsequent paired launches."""
import os, queue, threading
from datetime import datetime
import traceback
from account_window import AccountWindow
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import xml.etree.ElementTree as ET
import snapshots, console_check as check, updates
from brawl_source import check_sd, describe, scan
from card import prepare, download


def _spanish():
    """Spanish Windows gets the main setup path in Spanish."""
    try:
        import ctypes
        return ctypes.windll.kernel32.GetUserDefaultUILanguage()&0x3ff==0x0a
    except Exception:
        return False
ES=_spanish()
def T(en,es):
    return es if ES else en
from volumes import cards, verify_volume

GAME_DRIVE=("This is the drive with your Brawl game. Leave it in the Wii. Put your SD card in this PC and choose it.",
            "Esta es la unidad con tu juego Brawl. Déjala en la Wii. Pon tu tarjeta SD en la PC y elígela.")

def has_game(root):
    """A drive that already holds a Brawl image is the game drive, not the SD to set up."""
    try:
        return bool(scan(root)) or (Path(root)/"wbfs").exists()
    except OSError:
        return False

def record_failure(stage,exc):
    # Never persist arbitrary exception messages, filenames or pairing data.
    path=check.BASE.parent/"setup.log"
    details=[]
    for error in (exc,exc.__cause__ or exc.__context__):
        if error is None: continue
        frames=traceback.extract_tb(error.__traceback__)
        where=" > ".join(f"{f.name}:{f.lineno}" for f in frames[-5:])
        details.append(f"{type(error).__name__} errno={getattr(error,'errno',None)} "
                       f"winerror={getattr(error,'winerror',None)} {where}")
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("a",encoding="utf8") as out:
            out.write(f"{datetime.now().astimezone().isoformat(timespec='seconds')} | "
                      f"{stage} | {' | '.join(details)}\n")
        return path
    except OSError:
        return None

def failure_hint(exc):
    code=getattr(exc,"winerror",None)
    if code in (32,33): return "Close any app using the file, then retry."
    if code in (5,19): return "Check write permissions and the SD adapter's LOCK switch."
    if code in (21,23,1117,1167,1392):
        return "Stop writing. Check the reader and connection before retrying."
    if code==112: return "Check free space on the destination drive."
    return ""

def validate_target(root,expected,usb):
    verify_volume(root,expected)
    if root!=Path(root.anchor) or not expected or expected.filesystem!="FAT32":
        raise ValueError("Choose the top of a FAT32 SD card. Use More options for a staging folder.")
    if has_game(root):
        raise ValueError(T(*GAME_DRIVE))
    check_sd(root)
    if (root/"Project+/NETPLAY.GCT").exists():
        raise ValueError("This is a Dolphin card. Choose a separate Wii SD card.")
    snapshots.check_card(root)
    config=root/"Project+/launcher/config.xml"
    if config.exists():
        for p in (config,config.parent,config.parent.parent):
            snapshots.check_path(p)
        if config.stat().st_size>65536:
            raise ValueError("Unexpected Project+ settings. Keep the files intact and check your backup.")
        method=ET.parse(config).findtext("./launcher/config/global/loadMethod","").strip().lower()
        if method not in ("auto","usb" if usb else "disc"):
            raise ValueError("The existing Project+ launcher settings don't match your game. Choose Auto in Project+. Your settings were kept.")

# Both official Wii editions use the same launcher, loader and codeset.
# A recognized existing installation only needs pairing. No mod files are rewritten.
CORE={
    "apps/project+/boot.dol":"ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08",
    "apps/project+/loader.dol":"2e03afac0c83289660f6d3c25ba32b1fc0c1c83aadaf378e3b88a182d74e9edd",
    "apps/project+/textures.tpl":"c16a26bc253c6e9968a365064e949986cf9b5bc005ab03d947b8c696a9c9ace4",
    "Project+/RSBE01.GCT":"bd3ecff31f6e44e94d191dd8d6e4ea8c15736234f038872b60bdf7c81dbfe525",
}

def installed(root):
    complete=True
    for name,expected in CORE.items():
        path=root/name
        if not path.exists():
            complete=False
        elif not path.is_file() or snapshots.digest(path) not in (
                (expected,"68d761c2549119419156766d90382a1fe227c3daacb5f6c43c45ebef9d363130")
                if name=="apps/project+/boot.dol" else (expected,)):
            raise ValueError(f"Your existing build differs at {name}. Keep it. Custom files were left alone.")
    return complete and (root/"Project+/launcher/config.xml").is_file() and (root/"Project+/pf/plugins").is_dir()

def start_card(root,volume,usb,progress,backup):
    validate_target(root,volume,usb)
    if backup:
        progress("Backing up your SD to this PC",0,0)
        snapshots.protect([(root,volume)],progress)
        validate_target(root,volume,usb)

def confirm_card(root,edition,repair,backup):
    action="Repair missing files" if repair else "Install and pair"
    details=("Add only missing files. A conflict stops repair. Pairing stays unchanged."
             if repair else "Keep compatible Project+ files and pair Wii Check with this PC. "
             "Enable signed experimental game updates.")
    protection=("First, save a private copy of the SD on this PC." if backup else
                "No backup will be made. You won't have a new recovery copy.")
    return messagebox.askokcancel(action if backup else action+" without a backup?",
        f"SD card: {root}   /   Project+ {edition}\n\n{protection}\n\n{details}\n"
        "Download if needed: up to 1.8 GB.",
        icon="question" if backup else "warning",default="ok" if backup else "cancel")

def setup(root,volume,usb,edition,logs,server,ip,progress,*,backup=True):
    start_card(root,volume,usb,progress,backup)
    cache=check.BASE.parent/"downloads"
    progress("Checking your existing Project+ launcher",0,0)
    if not installed(root):
        progress("Looking for Project+ 3.2.1 on this PC",0,0)
        archive=download(cache,edition,lambda n,t:progress("Downloading Project+ "+edition,n,t))
        prepare(root,archive,edition,False,True,progress,volume)
        if not installed(root):
            raise ValueError("Incomplete installation. Check the SD before trying again.")
    validate_target(root,volume,usb)
    progress("Pairing Wii Check with this PC",0,0)
    folder=check.install(root,volume,ip,server.key,logs)
    try:
        import launcher_theme
        data=launcher_theme.atlas()
    except Exception:
        data=None
    if data and not (folder/"theme.bin").exists():
        verify_volume(root,volume)
        check.atomic(folder/"theme.bin",data)
    verify_volume(root,volume)

def repair_base(root,volume,usb,edition,cache,progress,*,backup=True):
    start_card(root,volume,usb,progress,backup)
    archive=download(cache,edition,lambda n,t:progress("Downloading Project+ "+edition,n,t))
    validate_target(root,volume,usb)
    # prepare verifies the official archive, preflights all conflicts and
    # publishes missing files only. Recheck the entire card before success.
    count=prepare(root,archive,edition,False,True,progress,volume)
    validate_target(root,volume,usb)
    if prepare(root,archive,edition,False,False,progress,volume):
        raise ValueError("Some files are still missing. Check the SD before trying again.")
    return count

def next_step(kind,current,offered):
    if kind in (b"BWG1",b"BWG3"):
        if offered and current<offered:
            return f"Sending game {offered}. Wait for the Wii to confirm installation. Then exit and open Project+ Launcher."
        if current:
            return f"Wii reported game {current}. When Wii Check finishes, exit and open Project+ Launcher."
        return "No game update available. Check that the signed package is present."
    if current<offered:
        return f"Wii Check {offered} is available. Wait for the Wii to finish, exit and reopen Wii Check once."
    return f"Wii Check {current} connected. Wait for the game module result on your TV."

class Guide:
    def __init__(self,root,advanced):
        self.root=root
        self.advanced=advanced
        try:
            import launcher_theme
            self.bg,self.paper,self.body,self.title_face=launcher_theme.setup(root)
        except Exception:
            self.bg,self.paper,self.body,self.title_face="#262626","#1f1f1f","Segoe UI","Segoe UI Semibold"
        self.themed=self.body=="BrawlMenu"
        root.minsize(736,468)
        self.shell=tk.Frame(root,bg=self.bg)
        self.shell.pack(fill="both",expand=True)
        side=tk.Frame(self.shell,bg=self.paper,width=216)
        side.pack(side="left",fill="y")
        side.pack_propagate(False)
        self.logo=tk.PhotoImage(file=str(Path(__file__).with_name("logo.png")))
        self.ball=self.logo.subsample(3)
        root.iconphoto(True,self.logo)
        tk.Label(side,text="  Brawl Online",image=self.ball,compound="left",anchor="w",
                 font=(self.title_face,-15),bg=self.paper,fg="#e9e9e9").pack(fill="x",padx=12,pady=(24,0))
        tk.Label(side,text="Wii setup",font=("Segoe UI",9),anchor="e",bg=self.paper,
                 fg="#b4b4b4").pack(fill="x",padx=18,pady=(0,22))
        self.nav=[]
        for title,fn in [("Wii setup",self.home),("Prepare Brawl",self.prep_game),("Account",lambda:AccountWindow(root)),("Recover files",self.recovery),("Open backups",self.backups),("More options",self.more)]:
            if self.themed and not self.nav:
                btn=ttk.Button(side,text=title,command=fn,style="BrawlMenu.TButton")
            else:
                btn=tk.Button(side,text=title,command=fn,anchor="w",font=(self.body,-16),
                padx=14,pady=7,bd=0,relief="flat",bg="#424242" if not self.nav else self.paper,fg="#e9e9e9",
                activebackground="#515151",activeforeground="white",disabledforeground="#9c9c9c")
            btn.pack(fill="x",padx=10,pady=2)
            self.nav.append(btn)
        footer=tk.Frame(self.shell,bg=self.paper)
        footer.pack(side="bottom",fill="x")
        for text in ("Brawl Online by sarahkittyy","Wii port by Hero88go and Seimy"):
            tk.Label(footer,text=text,fg="#dde6e6",bg=self.paper,font=(self.body,-13)).pack(side="left",expand=True,pady=12)
        self.panel=tk.Frame(self.shell,bg=self.bg,padx=22,pady=18)
        self.panel.pack(side="left",fill="both",expand=True)
        self.events=queue.Queue()
        self.stop=threading.Event()
        self.server=None
        self.busy=False
        self.logs=tk.BooleanVar(value=False)
        self.backup=tk.BooleanVar(value=True)
        self.edition=tk.StringVar(value="Lite")
        self.home()
        self.root.after(120,self.poll)

    def clear(self):
        for child in self.panel.winfo_children(): child.destroy()
        self.line("PROJECT+    /    WII 3.2.1",10,"#b4b4b4")
    def line(self,text,size=11,color="#ededed"):
        w=tk.Label(self.panel,text=text,bg=self.bg,fg=color,font=(self.title_face,-20) if size>14 else (self.body,-15),
                   wraplength=465,justify="left",anchor="w")
        w.pack(fill="x",pady=4)
        return w
    def button(self,text,fn,primary=False):
        b=ttk.Button(self.panel,text=text,command=fn,style=("Brawl.TButton" if primary else "BrawlPanel.TButton") if self.themed else ("Primary.TButton" if primary else "TButton"))
        b.pack(fill="x",pady=4)
        return b
    def home(self):
        self.clear()
        self.button(T("Multiplayer sign-in and Link Wii","Iniciar sesión y vincular Wii"),lambda:AccountWindow(self.root),True)
        self.line(T("1   /   Where is your Brawl?","1   /   ¿Dónde está tu Brawl?"),20)
        self.usb_button=self.button(T("My Brawl is on a USB drive","Mi Brawl está en un USB"),lambda:self.select(True),True)
        self.button(T("My Brawl is a disc","Mi Brawl es un disco"),lambda:self.select(False))
        self.line(T("Project+ goes on your SD card either way. Your USB or disc stays in the Wii.",
                    "Project+ siempre va en la tarjeta SD. Tu USB o disco se queda en la Wii."),10)
        self.line(T("Already set up? Open Brawl Online Wii Check on your Wii. Updates download automatically.",
                    "¿Ya está instalado? Abre Brawl Online Wii Check en tu Wii. Se actualiza solo."),10,"#b4b4b4")
        self.button(T("Already paired? Connect to Wii","¿Ya emparejado? Conectar a la Wii"),lambda:self.connect())
        self.button(T("Find my game on SD or USB","Buscar mi juego en SD o USB"),self.find_game)

    def prep_game(self):
        source=filedialog.askopenfilename(title="Choose US Brawl - NKit, ISO, RVZ or WBFS")
        if not source:
            return
        if not messagebox.askokcancel("Prepare Brawl", "Make a compact split copy on this computer? Allow 10 GB free. The verified NKit converter downloads once. No SD files will change."):
            return
        self.clear()
        self.line("Preparing Brawl",20)
        self.line("Checking for signed updates, converting and verifying. Leave this window open.")
        self.busy=True
        for button in self.nav:
            button.configure(state="disabled")
        self.root.protocol("WM_DELETE_WINDOW",self.close)
        results=queue.Queue()
        def work():
            try:
                import prep_app
                results.put(prep_app.run(source,Path.home()))
            except Exception as error:
                results.put(str(error))
        def done():
            if results.empty():
                self.root.after(250,done)
                return
            self.busy=False
            for button in self.nav:
                button.configure(state="normal")
            result=results.get()
            self.home()
            if isinstance(result,str):
                messagebox.showerror("Preparation stopped",result)
            else:
                folder,size=result
                messagebox.showinfo("Brawl is ready",f"Game copy {size/1e9:.2f} GB. Back up the card first. Copy RSBE01 into wbfs only if absent. Keep every part together.")
                os.startfile(folder)
        threading.Thread(target=work,daemon=True).start()
        self.root.after(250,done)

    def find_game(self):
        self.clear()
        self.line("Find Brawl",18)
        self.line("Checking removable drives connected to this PC. A disc in the Wii cannot be checked here.",10)
        result=self.line("Scanning...",10)
        def run():
            try:
                rows=[f"{v.root}  {describe(scan(v.root))}" for v,_ in cards()]
                results.put("\n\n".join(rows) or "No removable drives detected.")
            except OSError:
                results.put("Could not read the drives. Check the connection.")
        def show():
            if not result.winfo_exists(): return
            try: report=results.get_nowait()
            except queue.Empty:
                self.root.after(100,show)
                return
            result.configure(text=report[:270])
            if len(report)>270: messagebox.showinfo("Drive results",report)
        results=queue.Queue()
        threading.Thread(target=run,daemon=True).start()
        self.line("Already set up on SD? Open Wii Check on your Wii. No files are moved or downloaded by this check.",10)
        self.button("Back",self.home)
        self.root.after(100,show)

    def recovery(self):
        import recovery
        view=tk.Toplevel(self.root)
        recovery.show(view)
    def backups(self):
        if snapshots.BASE.is_dir():
            os.startfile(snapshots.BASE)
        else:
            messagebox.showinfo("Backups","No backup in this Windows profile yet. Choose Back up SD during setup to save a copy here.")
    def more(self):
        self.shell.pack_forget()
        self.advanced.pack(fill="both",expand=True,padx=12,pady=12)
    def select(self,usb):
        self.clear()
        self.usb=usb
        self.backup.set(True)
        self.line(T("2   /   Choose your SD card","2   /   Elige tu tarjeta SD"),18)
        self.line(T("Leave the Brawl USB in the Wii. Put only the SD card in this PC.","Deja el USB de Brawl en la Wii. Pon solo la SD en esta PC.") if usb
                  else T("Leave your disc in the Wii. Put the SD card in this PC.","Deja tu disco en la Wii. Pon la SD en esta PC."))
        found=cards()
        self.drives=[(v,label) for v,label in found if not has_game(v.root)]
        if len(found)>len(self.drives):
            self.line(T("Your Brawl game drive is hidden from this list. Leave it in the Wii.",
                        "Tu unidad con Brawl no aparece en la lista. Déjala en la Wii."),10,"#ffd695")
        self.choice=ttk.Combobox(self.panel,state="readonly",values=[label for _,label in self.drives])
        self.choice.pack(fill="x",pady=4)
        self.choice.bind("<<ComboboxSelected>>",lambda event:self.backup.set(True))
        if len(self.drives)==1: self.choice.current(0)
        else: self.choice.set(T("Choose your SD card","Elige tu SD") if self.drives else T("Insert the SD card, then click Refresh","Pon la SD y pulsa Refresh"))
        row=ttk.Frame(self.panel)
        row.pack(fill="x",pady=3)
        ttk.Button(row,text="Refresh",command=lambda:self.select(usb)).pack(side="right")
        ttk.Button(row,text="Browse...",command=self.browse).pack(side="right",padx=4)
        ttk.Label(row,text="Project+ 3.2.1").pack(side="left")
        ttk.Combobox(row,state="readonly",textvariable=self.edition,values=["Lite","Full"],width=8).pack(side="left",padx=8)
        self.line(T("New card? Keep Lite.","¿SD nueva? Deja Lite."),10)
        ttk.Checkbutton(self.panel,text=T("Back up SD to this PC first (recommended)","Copia de seguridad de la SD primero (recomendado)"),variable=self.backup).pack(anchor="w")
        self.button(T("Install","Instalar"),self.begin,True)
        actions=ttk.Frame(self.panel)
        actions.pack(fill="x",pady=4)
        ttk.Button(actions,text=T("Back","Atrás"),command=self.home).pack(side="left")
        ttk.Button(actions,text=T("Repair missing files only","Solo reparar archivos que faltan"),command=lambda:self.begin(True)).pack(side="right")
        # Timing results stay available for developers, out of the way of players.
        ttk.Checkbutton(self.panel,text=T("Send Wii Check timing results to this PC","Enviar resultados de Wii Check a esta PC"),variable=self.logs).pack(anchor="w",pady=(10,0))
    def browse(self):
        folder=filedialog.askdirectory(title="Choose the top of your SD card")
        if not folder: return
        try:
            p=Path(folder).resolve(strict=True)
            v=verify_volume(p)
            validate_target(p,v,self.usb)
            self.backup.set(True)
            self.drives=[(v,v.label())]
            self.choice.configure(values=[v.label()])
            self.choice.current(0)
        except Exception as exc: messagebox.showerror("Choose the SD",str(exc))
    def begin(self,repair=False):
        if self.choice.current()<0:
            messagebox.showinfo("Choose your SD","Select the SD drive first. Your USB game drive stays in the Wii.")
            return
        self.begin_volume(self.drives[self.choice.current()][0],repair)
    def begin_volume(self,volume,repair):
        try: validate_target(volume.root,volume,self.usb)
        except Exception as exc:
            record_failure("Validate SD",exc)
            messagebox.showerror("Check your SD",str(exc))
            return
        self.connect(volume,repair)
    def connect(self,volume=None,repair=False):
        if self.busy or self.server: return
        if not volume and not (check.BASE/"pair.key").is_file():
            messagebox.showinfo("First setup needed","No pairing on this Windows profile. Use the original PC or choose USB or disc for first setup.")
            return
        edition,logs=self.edition.get(),self.logs.get()
        backup=self.backup.get() if volume else True
        if volume:
            if not confirm_card(volume.root,edition,repair,backup): return
        elif not messagebox.askokcancel("Connect to Wii?",
                "Leave the SD and USB in your Wii. Enable signed experimental game updates for paired cards?"):
            return
        for button in self.nav: button.configure(state="disabled" if button["text"]!="Open backups" else "normal")
        self.busy=True
        self.clear()
        self.title=self.line("2   /   Keep the SD inserted" if volume else "Connecting to your Wii",18)
        self.stage=self.line("Checking your SD..." if repair else "Starting the PC link...")
        self.bar=ttk.Progressbar(self.panel,mode="indeterminate")
        self.bar.pack(fill="x",pady=14)
        self.bar.start(25)
        self.hint=self.line("Wait for the safe eject message. Leave this window open." if volume else "Keep both devices on the same home network.",10)
        self.footer=self.line("",10,"#a6c9ff")
        self.feed=self.line("",10,"#b4b4b4")
        self.root.protocol("WM_DELETE_WINDOW",self.close)
        stage="Checking the SD" if repair else "Starting the PC link"
        def progress(text,n,total):
            nonlocal stage
            stage=text
            self.events.put(("progress",text,n,total))
        def run():
            nonlocal stage
            try:
                if repair:
                    count=repair_base(volume.root,volume,self.usb,edition,check.BASE.parent/"downloads",progress,backup=backup)
                    self.events.put(("repaired",count))
                    return
                ip=check.address()
                self.server=check.serve(ip,lambda m:self.events.put(("report",m)))
                self.server.activity=lambda *a:self.events.put(("activity",*a))
                updates.refresh(self.server,True,online=False)
                if not self.server.game: raise ValueError("Missing signed game package. Download the complete Windows installer.")
                if volume:
                    stage="Checking the SD"
                    setup(volume.root,volume,self.usb,edition,logs,self.server,ip,progress,backup=backup)
                stage="Saving PC settings"
                check.atomic(check.BASE/"enable-game-321",b"321")
                self.events.put(("ready",bool(volume)))
            except Exception as exc:
                report=record_failure(stage,exc)
                if self.server:
                    self.server.shutdown()
                    self.server.server_close()
                    self.server=None
                self.events.put(("error",str(exc) or type(exc).__name__,stage,
                                 failure_hint(exc),report,volume,repair))
                return
            while not self.stop.is_set():
                try:
                    result=updates.refresh(self.server,True)
                    self.events.put(("feed",result))
                except (OSError,ValueError):
                    self.events.put(("feed","Local files only"))
                if self.stop.wait(600): break
        threading.Thread(target=run,daemon=True).start()
    def close(self):
        if self.busy:
            messagebox.showinfo("Setup running","Keep the SD inserted while setup finishes.")
            return
        self.stop.set()
        self.root.destroy()
    def poll(self):
        while not self.events.empty():
            event,*args=self.events.get()
            if event=="progress":
                text,n,total=args
                measured=total>1
                if measured:
                    self.bar.stop()
                    self.bar.configure(mode="determinate",value=100*n/total)
                elif self.bar["mode"]!="indeterminate":
                    self.bar.configure(mode="indeterminate")
                    self.bar.start(25)
                self.stage.configure(text=text+(f"   {100*n//total}%" if measured else ""))
            elif event=="error":
                self.busy=False
                self.bar.stop()
                self.clear()
                for button in self.nav: button.configure(state="normal")
                detail,stage,hint,report,volume,repair=args
                self.line("Stopped while "+stage.lower(),18,"#ffd695")
                reason=tk.Text(self.panel,height=4,wrap="word")
                reason.insert("1.0",detail)
                reason.configure(state="disabled")
                reason.pack(fill="x",pady=4)
                if hint: self.line(hint,10)
                if volume:
                    self.line("Verified downloads are reused. Check the SD selection before retrying.",10)
                    self.button("Retry repair" if repair else "Retry setup",
                                lambda v=volume,fix=repair:self.begin_volume(v,fix),True)
                    self.button("Select another card",lambda:self.select(self.usb))
                else:
                    self.button("Back to setup",self.home,True)
                if report:
                    self.button("Open local error log",lambda path=report:os.startfile(path))
            elif event=="repaired":
                self.busy=False
                self.bar.stop()
                self.clear()
                for button in self.nav: button.configure(state="normal")
                self.line("Project+ verified",18)
                self.line(f"Added {args[0]} missing files. Pairing unchanged. Safely eject the SD and run Wii Check for the online plugin.")
                self.button("Back",self.home)
            elif event=="ready":
                self.busy=False
                self.bar.stop()
                self.bar.pack_forget()
                self.title.configure(text="3   /   Safely eject the SD now" if args[0] else "Ready for Wii Check")
                self.stage.configure(text=("Put the SD back in your Wii. " if args[0] else "")+"Open Homebrew Channel, then Brawl Online Wii Check. Keep this app open only if upgrading an older checker.")
                self.hint.configure(text="Reopen Wii Check after each update. When current, use minus or GameCube L to check again.")
                self.footer.configure(text="Use Wii Check for updates. Skip Project+ Update. This test verifies menus only.")
            elif event=="feed":
                game=int.from_bytes(self.server.game[4:8],"big")
                status=f"Wii Check {self.server.checker[0]}   /   Game {game}   /   "
                if "Local files only" in args[0]:
                    status+="PC cache ready. The Wii downloads new releases directly."
                elif "Skipped" in args[0]:
                    status+="Some releases could not be verified. Using verified files only."
                else: status+="PC release feed connected"
                self.feed.configure(text=status)
            elif event=="activity":
                if self.busy: continue
                self.title.configure(text="Wii connected")
                self.stage.configure(text=next_step(*args))
            elif event=="report":
                if self.busy: continue
                m=args[0]
                self.footer.configure(text=f"Timing report received on this PC. {m['count']}/120 checks, {m['failures']} errors.")
        self.root.after(120,self.poll)
