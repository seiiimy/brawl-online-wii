"""Independent Wii U Wii Mode setup preview. Run from the PC only."""
import card
import companion
import sys

title="Brawl Online / Wii U - vWii setup preview"
banner="BRAWL ONLINE    /    Wii U    /    vWii PREVIEW"
methods=["Disc","USB"]
help_text=("Use the SD root with an existing vWii Homebrew Channel. Disc or previously "
           "configured vWii USB game drive only. Never select a Wii U formatted drive. "
           "No IOS changes. Hardware compatibility is unverified.")
success="Base verified. In Wii Mode open Homebrew Channel, then Project+ Launcher. Hardware play unverified."

def prepare(root,archive,edition,hackless=False,write=False,progress=lambda *a:None,expected=None):
    if hackless:
        raise ValueError("This profile requires the vWii Homebrew Channel")
    return card.prepare(root,archive,edition,False,write,progress,expected,app_only=True)

if __name__=="__main__":
    companion.main(sys.modules[__name__])
