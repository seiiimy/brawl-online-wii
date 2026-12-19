"""Signed Wii releases. GitHub authentication stays in the local GitHub CLI."""
from pathlib import Path
import ctypes, hashlib, json, os, subprocess, sys
from console_check import BASE, VERSION, atomic, MAX_PAYLOAD, LEGACY_PAYLOAD

PIN=bytes.fromhex("dee4d2abf0f5630111a2abfe76985765acc258d3c8113c362f2b0da0b377124c721819982eb084a283923cffe267a0966350d2c155fe4eb0836dd0bb8f0531ba")
HOSTED=bytes.fromhex("355ece57aa47246720708a3d5303e36c3e65d248e18aa982152195f22ec2eb3ecc0a264fb77c537ba58b6b63cf84299e09fed54dcfdf06fa3f36bff24e829d1d")
REPO="repos/seiiimy/brawl-online-wii/releases"
CHANNEL="wii-321-"
NAMES={b"BWC1":"checker.bwc",b"BWG1":"game.bwg"}
MAX=MAX_PAYLOAD+8

def verify(data,kind):
    if not 328<=len(data)<=MAX or data[:4]!=kind or kind not in NAMES:
        raise ValueError("Wrong update type or size")
    return verify_signature(data)


def verify_signature(data):
    v=int.from_bytes(data[4:8],"big")
    if not 1<=v<=0x7fffffff:
        raise ValueError("Invalid version")
    h=hashlib.sha256(data[:8]+data[72:]).digest()
    lib=ctypes.WinDLL("bcrypt.dll",winmode=0x800)
    alg=ctypes.c_void_p()
    key=ctypes.c_void_p()
    try:
        if lib.BCryptOpenAlgorithmProvider(ctypes.byref(alg),"ECDSA_P256",None,0):
            raise ValueError("Windows signature provider unavailable")
        blob=b"ECS1\x20\0\0\0"+(HOSTED if (data[:4]==b"BWC1" and v>=12) or (data[:4]==b"BWG1" and v>=4) else PIN)
        if lib.BCryptImportKeyPair(alg,None,"ECCPUBLICBLOB",ctypes.byref(key),blob,len(blob),0):
            raise ValueError("Invalid public key")
        if lib.BCryptVerifySignature(key,None,h,len(h),data[8:72],64,0):
            raise ValueError("Invalid release signature")
        return v
    finally:
        if key: lib.BCryptDestroyKey(key)
        if alg: lib.BCryptCloseAlgorithmProvider(alg,0)

def api(path,binary=False):
    gh=Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"GitHub CLI/gh.exe"
    if not gh.is_file(): raise OSError("GitHub CLI unavailable")
    command=[str(gh),"api","--hostname","github.com",REPO+path]
    if binary: command+=["-H","Accept: application/octet-stream"]
    return subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,
        timeout=30,creationflags=subprocess.CREATE_NO_WINDOW).stdout

def latest():
    for release in json.loads(api("?per_page=50")):
        if release["draft"] or not release["tag_name"].startswith(CHANNEL): continue
        return {a["name"]:a for a in release["assets"] if a["name"] in NAMES.values()
                and 328<=a["size"]<=MAX and a["state"]=="uploaded"}
    return {}

def refresh(server,allow_game,base=BASE,source=None,online=True):
    source=source or Path(sys.executable if getattr(sys,"frozen",False) else __file__).parent
    try:
        assets=latest() if online else {}
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        assets={}
    messages=[]
    for kind,name in NAMES.items():
        if kind==b"BWG1" and not allow_game: continue
        target=base/name
        best=VERSION if kind==b"BWC1" else 0
        chosen=None
        bridge=base/("small-"+name)
        small=None
        for path in (target,bridge,Path(getattr(sys,"_MEIPASS",source))/name,source/name,None):
            try:
                if path is None:
                    a=assets.get(name)
                    if not a: continue
                    data=api("/assets/"+str(int(a["id"])),True)
                    if len(data)!=a["size"]: raise ValueError("Incomplete release")
                else:
                    if not path.is_file() or path.stat().st_size>MAX: continue
                    data=path.read_bytes()
                v=verify(data,kind)
                if len(data)<=LEGACY_PAYLOAD+8 and (small is None or v>small[0]):
                    small=(v,data)
                if v>best:
                    best,chosen=v,data
            except (OSError,subprocess.SubprocessError,ValueError,KeyError):
                messages.append("Skipped unreadable or invalid "+name)
        if small:
            version,packet=small
            if chosen and len(chosen)>LEGACY_PAYLOAD+8 and (not bridge.exists() or
                    bridge.stat().st_size!=len(packet) or bridge.read_bytes()!=packet):
                atomic(bridge,packet)
            if kind==b"BWC1": server.small_checker=(version,packet[8:])
            else: server.small_game=packet
        if chosen:
            if not target.exists() or target.stat().st_size!=len(chosen) or target.read_bytes()!=chosen:
                atomic(target,chosen)
            if kind==b"BWC1": server.checker=(best,chosen[8:])
            else: server.game=chosen
        messages.append(("Wii Check " if kind==b"BWC1" else "Game ")+(str(best) if best else "unavailable"))
    if not assets: messages.append("Local files only. Private releases require GitHub CLI access.")
    return " / ".join(messages)
