"""Generate the private SYR LAB 5 ZIP directly from Hero's original Preview ZIP.
Python 3 standard library. Offline. Writes a new archive only.
"""
import hashlib
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

# Byte delta including the USB reader, archive guard, retry and slot diagnostics.
CHANGES = [
    (22068, "38a3006438930a5738c000067cc903a684c4000494c500044200fff83cc0204160c6f3cc90db59883cc0803e60c6e38490db598cb0db5a9a80610024"),
    (787431, "4be8e3c13c80805060847b704be8e3f97f84e378881c00002c00002f4182000c3800002f980500004be8e3dd907e00007fc3f3784bab35ed2c03000041820040388000002c0400004182004c3c80805a80a496802c0500054082003c8064968c28030000418200304be6c0dd7fc3f3784bab35b12c0300004082001c7fa3eb783881000838a0007f4be8e339"),
    (1495663, "383863e1a0389f00e438a001704800004938630244389f06a438a0012848000039809f0718949ffdd07c00f86c7c0004ac7c00ffac4be6ec65"),
    (1495824, "90010014"),
    (1495831, "4160a5f3b83d80803f388ce2b490850000388ce30090850004388ce30890850008388ce3649085000c388ce37c"),
    (1495879, "10388ce38490850014388ce4c090850018388ce4e8"),
    (1495903, "1c3c60805948000020818311d43d8c7fe3280c860040820550480008fc"),
    (1497131, "09"),
    (1497194, "0044"),
    (1497239, "05"),
    (1497247, "07"),
    (1497255, "08"),
    (1497260, "3863ffff7c0330404082ff744bffffb47c661b794082faa8480002a87c6b1b78480000094bfffff83d80cd00814c00c0556b083c694a0020812c00c0514906b4912c00c07c0006ac3d000079356bffff408200083d0002c67cec42a67d2c42a67d2748507c0940404180fff42c0b00004082ffc44e800020396000014bffffac3860000e4bffff98396000044bffff9c4be6f4c9918311d4398c0008918311dc398cfe2c918311a4398c0010918311e44bffffd8"),
    (1497648, "480000103d80803e618cebc84bffff043ca080003cc0803f60bc0001"),
    (1497836, "48000014396000024bfffde0396000034bfffdd8"),
    (1497927, "0a"),
    (1497939, "06"),
    (1497947, "0b"),
    (1497963, "0d"),
    (1498195, "0c"),
]

def check(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Unexpected build. Use only the original private Preview 059 input.")

def main(source, output):
    with ZipFile(source) as z:
        dol = bytearray(z.read("apps/bo-preview/boot.dol"))
        meta = z.read("apps/bo-preview/meta.xml")
    check(dol, "9bb91df2ce2b38596f46650d46543ef961a328b7882c4f9e891ebf132205b5c0")
    for offset, payload in CHANGES:
        data = bytes.fromhex(payload)
        dol[offset:offset + len(data)] = data
    meta = meta.replace(b"0.2.59 9bb91df2", b"0.2.59 USB SYR LAB 5")
    check(dol, "bee650f7c4ddf2a602efd82510c9798eb06ae55670cb46621c6e835bd593bec3")
    check(meta, "d4bab922307bc7350e93549457880532504396f05caa9ffee2e6741181146bb7")
    with ZipFile(output, "x") as z:
        for name, data, seconds in [("boot.dol", dol, 48), ("meta.xml", meta, 50)]:
            info = ZipInfo("apps/bo-preview/" + name, (2026, 12, 19, 11, 53, seconds))
            info.create_system = 0
            z.writestr(info, data, compress_type=ZIP_DEFLATED)

if __name__ == "__main__":
    main(*sys.argv[1:])
