"""One release push from a tested checkout. No signing key or GitHub token goes into an asset."""
import argparse, os, subprocess, tempfile, hashlib
from pathlib import Path
import updates

ROOT=Path(__file__).resolve().parents[1]
BASE="f42d8f011f1386f59bf9f30b1411f1fc23cbec67"
REPO="seiiimy/brawl-online-wii"
BRANCH="crossplay/input-session"

def check(upstream):
    def git(*args,env=None):
        return subprocess.check_output(["git","-C",upstream,*args],env=env,text=True).strip()
    git("fetch","--no-tags","https://github.com/sarahkittyy/brawlonline.net.git","main")
    tip=git("rev-parse","FETCH_HEAD")
    with tempfile.TemporaryDirectory() as tmp:
        env=dict(os.environ,GIT_INDEX_FILE=str(Path(tmp)/"index"))
        git("read-tree",tip,env=env)
        git("apply","--cached","--check",*[str(ROOT/f) for f in
            ("wii-native.patch","desktop-wifi.patch","wii-setup.patch","wii-history.patch")],env=env)
    changes=git("diff","--name-only",BASE,tip).splitlines()
    print("Patches apply to",tip)
    risky=[p for p in changes if not p.startswith(("docs/","website/")) and not p.endswith(".md")]
    if risky:
        print("\n".join(risky))
        raise SystemExit("Review upstream changes and repeat interoperability tests before advancing BASE.")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("upstream",type=Path)
    ap.add_argument("--release",type=Path,help="Tested signed assets and release notes")
    args=ap.parse_args()
    check(args.upstream.resolve())
    if not args.release: return
    d=args.release.resolve()
    game,checker=d/"game.bwg",d/"checker.bwc"
    g=updates.verify(game.read_bytes(),b"BWG1")
    v=updates.verify(checker.read_bytes(),b"BWC1")
    exe=d/"dist/BrawlWiiSetupCheck.exe"
    files=[game,checker,d/"NOTICES.txt",exe]
    for extra in [d/"BrawlWii-Mac-Manual.zip",d/"brawl-wii-check.zip",d/"dist/BrawlWiiRecover.exe"]:
        if extra.is_file(): files.append(extra)
    notes=d/"notes.md"
    for p in files:
        if hashlib.sha256(p.read_bytes()).hexdigest() not in notes.read_text(encoding="utf8"):
            raise SystemExit("Record verified SHA-256 in notes for "+p.name)
    def git(*a):
        return subprocess.check_output(["git","-C",ROOT,*a],text=True).strip()
    if git("branch","--show-current")!=BRANCH or git("status","--porcelain"):
        raise SystemExit("Publish from a clean Wii development branch")
    sha=git("rev-parse","HEAD")
    git("push","origin","HEAD:refs/heads/"+BRANCH)
    import channel
    channel.publish(game,checker)
    subprocess.run(["gh","release","create",updates.CHANNEL+f"g{g}-c{v}","-R",REPO,"--target",sha,
        "--prerelease","--title",f"Wii 3.2.1 updates - game {g}, checker {v}","--notes-file",notes,*files],check=True)

if __name__=="__main__": main()
