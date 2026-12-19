"""Maintainer checks for the Wii service. Only validated packages may advance it."""
import hashlib,hmac,os,secrets,struct,subprocess,urllib.request,time
from pathlib import Path
import updates

WORKER=Path(__file__).resolve().parents[1]/"worker"
URL="https://brawl-wii-updates.firescribe-share-worker.workers.dev/v1"

def current(product,*,bridge=False):
    # Pre-11 consoles must get the original-key migration, even when a newer
    # release is available. Maintainer audits should see the actual live build.
    key=(WORKER/"channel.bin").read_bytes()
    if len(key)!=32: raise ValueError("Missing local channel provisioning")
    kind={b"BWG1":b"BWG1" if bridge else b"BWG3",b"BWC1":b"BWU1" if bridge else b"BWU2"}[product]
    packet=struct.pack(">4sI8s16x",kind,11 if product==b"BWC1" and not bridge else 0,secrets.token_bytes(8))
    req=urllib.request.Request(URL,packet+hmac.digest(key,packet,"sha256"),
        {"User-Agent":"BrawlWii/5","Content-Type":"application/octet-stream","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=30) as response:
        data=response.read(updates.MAX+45)
        if len(data)>updates.MAX+44: raise ValueError("Oversized update reply")
    if (len(data)<52 or data[:4]!=b"BWR1" or data[8:16]!=packet[8:16] or
        int.from_bytes(data[16:20],"big")!=len(data)-52 or
        not hmac.compare_digest(data[-32:],hmac.digest(key,data[:-32],"sha256"))):
        raise ValueError("Bad update response")
    if product==b"BWC1" and not bridge and len(data)==52 and int.from_bytes(data[4:8],"big")==11:
        return current(product,bridge=True)
    result=product+data[4:8]+data[20:-32]
    updates.verify(result,product)
    return result

def validate(old,new):
    if old!=new and new[4:8]<=old[4:8]:
        raise ValueError("Build rollback or reuse of a released version")

def publish(game,checker):
    assets={b"BWG1":game.read_bytes(),b"BWC1":checker.read_bytes()}
    if assets[b"BWC1"]!=current(b"BWC1",bridge=True):
        raise ValueError("Leave the original signed bridge intact. Publish new checkers through the shared branch.")
    if assets[b"BWG1"]!=current(b"BWG1",bridge=True):
        raise ValueError("Game 3 is the legacy bridge. Publish gameplay on crossplay/input-session.")
    changed=False
    for product,new in assets.items():
        updates.verify(new,product)
        old=current(product,bridge=True)
        validate(old,new)
        changed |= old!=new
    if changed:
        updates.atomic(WORKER/"game.bin",assets[b"BWG1"])
        updates.atomic(WORKER/"checker.bin",assets[b"BWC1"])
        cmd=["node",os.environ["BRAWL_WRANGLER_JS"]] if os.getenv("BRAWL_WRANGLER_JS") else ["wrangler"]
        subprocess.run(cmd+["deploy","-c","wrangler.toml"],cwd=WORKER,check=True)
    for product,new in assets.items():
        for delay in (0,2,4,8,16):
            time.sleep(delay)
            if current(product,bridge=True)==new: break
        else: raise ValueError("Wait for propagation, confirm bytes and retry")
        print("Live Wii",product.decode(),int.from_bytes(new[4:8],"big"),hashlib.sha256(new).hexdigest())
