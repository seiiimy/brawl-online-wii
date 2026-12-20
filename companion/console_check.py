"""Optional local link to the standalone Brawl Wii timing checker."""
from pathlib import Path
import sys, os, socket, socketserver, struct, threading, secrets, tempfile
import ipaddress, hmac, json, hashlib
from volumes import verify_volume

MAX_PAYLOAD = 4 * 1024 * 1024
LEGACY_PAYLOAD = 1024 * 1024
VERSION = 11
PORT = 43281
APP = "brawl-wii-check"
BASE = Path(os.environ.get("LOCALAPPDATA",Path.home()))/"BrawlWii"/"check"
ASSETS = Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent.parent))/"console"/"build"
META = b"""<?xml version="1.0" encoding="UTF-8"?>
<app version="1"><name>Brawl Online Wii Check</name>
<coder>Brawl Online by sarahkittyy / Wii port by Hero88go and Seimy</coder>
<version>11</version><short_description>Direct Wii updates and timing</short_description>
<long_description>Checks signed Wii releases without a PC. This app does not launch online games. HOME or START exits.</long_description></app>
"""

def address():
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1",9))  # route lookup only, sends no packet
        return s.getsockname()[0]

def local(ip):
    addr=ipaddress.IPv4Address(ip)
    return any(addr in ipaddress.ip_network(net) for net in
               ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16"))

def atomic(path,data):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        if tmp.read_bytes()!=data:
            raise OSError("Card verification failed")
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def key_for(base):
    base.mkdir(parents=True,exist_ok=True)
    path=base/"pair.key"
    if not path.exists():
        with path.open("xb") as f:
            f.write(secrets.token_bytes(32))
    key=path.read_bytes()
    if len(key)!=32:
        raise ValueError("Invalid pairing file on this PC")
    return key

def executable(assets):
    binary=(assets/"boot.dol").read_bytes()
    if not 256<=len(binary)<=MAX_PAYLOAD-64:
        raise ValueError("Invalid Wii Check build")
    if getattr(sys,"frozen",False):
        signature=(assets/"boot.sig").read_bytes()
        if (len(signature)!=64 or hashlib.sha256(signature+binary).hexdigest()!=
                "22ece9cd4cab4196691bdbb3eb02b0c820c6a7e588f50748e358156a4dd172ff"):
            raise ValueError("Bundled Wii Check verification failed")
    return binary

def install(root,expected,ip,key,logs,assets=ASSETS):
    root=Path(root).resolve(strict=True)
    verify_volume(root,expected)
    if not local(ip) or len(key)!=32:
        raise ValueError("Connect to a private home network first.")
    if root.name.lower() in ("apps","private","project+") or (root/"Project+/NETPLAY.GCT").exists():
        raise ValueError("Select the root of a separate Wii SD card")
    from snapshots import check_card
    check_card(root)
    folder=root/"apps"/APP
    for p in (root/"apps",folder):
        if p.is_symlink() or p.is_junction() or not p.resolve().is_relative_to(root):
            raise ValueError("Unsafe installation path")
    binary=executable(assets)
    version,meta=VERSION,META
    # A packaged Companion can install its signed release directly, even offline.
    bundled=Path(getattr(sys,"_MEIPASS",assets))/"checker.bwc"
    if bundled.is_file():
        import updates
        packet=bundled.read_bytes()
        version=updates.verify(packet,b"BWC1")
        if version<42 or f"BOWII-BUILD-TAG:{version};".encode() not in packet[72:]:
            raise ValueError("Unexpected bundled launcher")
        binary=packet[72:]
        meta=(META.replace(b"Brawl Online Wii Check",b"Brawl Online for Wii")
              .replace(b"<version>11</version>",f"<version>{version}</version>".encode())
              .replace(b"Direct Wii updates and timing",b"Play and update Brawl Online")
              .replace(b"This app does not launch online games. ",b"")
              .replace(b"</app>",b"<ahb_access/></app>"))
    license_text=(assets/"mbedtls-LICENSE.txt").read_bytes()
    if not 256<=len(binary)<=MAX_PAYLOAD-64:
        raise ValueError("Invalid Wii Check build")
    folder.mkdir(parents=True,exist_ok=True)
    boot=folder/"boot.dol"
    managed=("installed.bin","boot.dol","meta.xml","pair.bin","mbedtls-LICENSE.txt","previous.dol")
    for name in managed:
        entry=folder/name
        if entry.is_symlink() or entry.is_junction() or (entry.exists() and not entry.is_file()):
            raise ValueError("Unexpected item in Wii Check folder")
    if any((folder/name).exists() for name in managed) and (
            not (folder/"meta.xml").is_file() or
            not any(name in (folder/"meta.xml").read_bytes() for name in
                    (b"<name>Brawl Online Wii Check</name>",b"<name>Brawl Online for Wii</name>"))):
        raise ValueError("Existing app does not match Wii Check")
    marker=folder/"installed.bin"
    if marker.exists():
        if marker.stat().st_size!=4:
            raise ValueError("Invalid Wii Check version marker. Check the card backup.")
        installed=int.from_bytes(marker.read_bytes(),"big")
        if installed>version:
            raise ValueError("This card has a newer Wii Check. Open a newer companion to pair.")
    cfg=b"BWP1"+socket.inet_aton(ip)+key+struct.pack(">I",int(logs))
    for name,data in [("meta.xml",meta),("mbedtls-LICENSE.txt",license_text),("pair.bin",cfg),("boot.dol",binary)]:
        verify_volume(root,expected)
        dest=folder/name
        if dest.is_symlink():
            raise ValueError("Linked card file")
        if dest==boot and boot.exists():
            previous=boot.read_bytes()
            if previous==binary:
                continue
            atomic(folder/"previous.dol",previous)
        atomic(dest,data)
    verify_volume(root,expected)
    atomic(marker,struct.pack(">I",version))
    return folder

def response(packet,key,dol,save,game=None):
    if len(packet)!=64 or not hmac.compare_digest(packet[32:],hmac.digest(key,packet[:32],"sha256")):
        raise ValueError("Unpaired request")
    kind,version,nonce,count,capture,restore,errors=struct.unpack(">4sI8s4I",packet[:32])
    offered,dol=dol if isinstance(dol,tuple) else (VERSION,dol)
    if kind in (b"BWG1",b"BWG3"):
        if any((count,capture,restore,errors)) or version>0x7fffffff:
            raise ValueError("Invalid game request")
        offered,dol=0,b""
        if game:
            if game[:4]!=b"BWG1" or not 328<=len(game)<=MAX_PAYLOAD+8:
                raise ValueError("Invalid game package")
            offered=int.from_bytes(game[4:8],"big")
            if not 1<=offered<=0x7fffffff:
                raise ValueError("Invalid game version")
            dol=game[8:]
    elif kind not in (b"BWL1",b"BWU1",b"BWL3",b"BWU2") or not 1<=version<=0x7fffffff:
        raise ValueError("Unsupported client")
    if kind in (b"BWL1",b"BWL3"):
        if count>120 or errors>1:
            raise ValueError("Invalid metrics")
        save(dict(build=version,count=count,saveTicks=capture,restoreTicks=restore,failures=errors))
    payload=dol if version<offered else b""
    if len(payload)>MAX_PAYLOAD:
        raise ValueError("Build too large")
    if len(payload)>LEGACY_PAYLOAD and kind in (b"BWG1",b"BWU1",b"BWL1"):
        offered,payload=version,b""
    result=struct.pack(">4sI8sI",b"BWR1",offered,nonce,len(payload))+payload
    return result+hmac.digest(key,result,"sha256")

class Handler(socketserver.StreamRequestHandler):
    timeout=6
    def handle(self):
        if not local(self.client_address[0]):
            return
        try:
            def save(data):
                atomic(self.server.base/"latest.json",(json.dumps(data)+"\n").encode())
                self.server.report(data)
            packet=self.rfile.read(64)
            checker=self.server.checker
            # Old clients trust the original key. Send the bundled signed
            # migration first even when the PC already cached a newer build.
            if packet[:4] in (b"BWL1",b"BWU1") and int.from_bytes(packet[4:8],"big")<11:
                checker=(VERSION,self.server.binary)
            elif packet[:4] in (b"BWL1",b"BWU1") and len(checker[1])>LEGACY_PAYLOAD:
                checker=getattr(self.server,"small_checker",checker)
            game=self.server.game
            if packet[:4]==b"BWG1" and game and len(game)>LEGACY_PAYLOAD+8:
                game=getattr(self.server,"small_game",game)
            reply=response(packet,self.server.key,checker,save,game)
            self.wfile.write(reply)
            activity=getattr(self.server,"activity",None)
            if activity:
                activity(packet[:4],int.from_bytes(packet[4:8],"big"),int.from_bytes(reply[4:8],"big"))
        except (OSError,ValueError):
            return

def serve(ip,report,base=BASE,assets=ASSETS):
    if not local(ip):
        raise ValueError("Connect to a private home network first.")
    key=key_for(base)
    binary=executable(assets)
    signature=(assets/"boot.sig").read_bytes()
    if len(signature)!=64 or not 256<=len(binary)<=MAX_PAYLOAD-64:
        raise ValueError("Invalid signed build")
    server=socketserver.TCPServer((ip,PORT),Handler)
    server.key=key
    server.game=None
    server.binary=signature+binary
    server.checker=(VERSION,server.binary)
    server.base=base
    server.report=report
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server
