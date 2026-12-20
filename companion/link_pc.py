"""Local-only Windows Brawl Online link. Never upload or print the play key."""
import json
import os
from pathlib import Path
import sys
import volumes
import wii_account as wi
from accounts import AccountError

class PcAccount:
    _staging=False
    def __init__(self,path):
        if not path.is_file() or path.stat().st_size>16384:
            raise AccountError("Sign in to Brawl Online on PC first, then run Link Wii again.")
        data=json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data,dict):
            raise AccountError("Unexpected PC account format. Sign in again.")
        self.user={k:data.get(k) for k in ("uid","playKey","displayName","connectCode")}
        wi.encode(self.user,"Project+:"+"0"*32)
    @property
    def code(self):
        return self.user["connectCode"]
    def game_identity(self):
        return self.user

def pc_path():
    return Path(os.environ["APPDATA"])/"Brawl Online/netplay/User/Online/user.json"

def drives():
    for letter in "DEFGHIJKLMNOPQRSTUVWXYZAB":
        root=Path(letter+":/")
        try:
            if (root/"apps/brawl-wii-check/game.bwg").is_file():
                v=volumes.volume(root)
                if v and v.root==root and v.filesystem=="FAT32":
                    yield v
        except (ValueError,OSError):
            continue

def main():
    print("Brawl Online  /  Link Wii\n")
    path=pc_path()
    if not path.is_file():
        print("Sign in on PC, then launch Brawl Online once.")
        custom=input("Custom install? Drop your Brawl Online User/Online/user.json here or press Enter to exit.\n").strip().strip('"')
        if not custom: return 1
        path=Path(custom)
        if not path.is_absolute() or path.name.lower()!="user.json" or path.parent.name.lower()!="online" or path.drive.startswith("\\\\"):
            raise AccountError("Choose the local Brawl Online User/Online/user.json.")
    pc=PcAccount(path)
    print("PC account   ",pc.user["connectCode"])
    cards=list(drives())
    if not cards:
        raise AccountError("Connect your FAT32 Wii USB drive or SD card. Open Brawl Online on Wii once to update it first.")
    for i,v in enumerate(cards,1):
        print(i,v.label())
    choice="1" if len(cards)==1 else input("Drive number   ").strip()
    if not choice.isdecimal() or not 1<=int(choice)<=len(cards):return 1
    v=cards[int(choice)-1]
    root=v.root
    target=wi.destination(root,v)
    if target.exists():
        print("There is already a link on",root)
        if input("Type UNLINK to remove just this link, or Enter to keep it. ").strip()=="UNLINK":
            wi.unlink(root,v)
            print("Unlinked. Run again to link another account.")
        return 0
    wi.require_player_build(root,target.parent/"PPOnline.rel")
    wi.build_key(root)
    print("Anyone with this drive can play as you. Keep it private.")
    print("Only your game profile and play key go on the drive. No password or PC session.")
    if input(f"Link {pc.user['connectCode']} to {root}? [Y/N] ").strip().upper()!="Y":return 1
    wi.link(pc,root,v,backup=False)
    print("Linked. Safely eject the drive, connect it to Wii and launch Brawl Online.")
    return 0

if __name__=="__main__":
    try: sys.exit(main())
    except AccountError as e: print(e)
    except (OSError,ValueError,KeyError,EOFError): print("Could not verify the profile or drive. Check the connection and sign in again.")
    sys.exit(1)
