"""Host checks for sign-in without a PC: builds test_signin.cpp, runs it in a temporary directory, then
compares its bo-player.bin with the companion's own encoder (companion/wii_account.py encode) and its QR codes
with a reference encoder and a decoder when they are installed (segno, opencv-python-headless).
    python3 console/run_signin.py [extra-python-path [qr-directory]]"""
import os, subprocess, sys, tempfile, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
sys.path.insert(0, str(HERE.parent / "companion"))


def main():
    if len(sys.argv) > 2:   # QR files written by test_signin elsewhere (a Windows Python with the decoders)
        return check_qr(Path(sys.argv[2]))
    with tempfile.TemporaryDirectory() as t:
        exe = Path(t) / "signin"
        subprocess.run(["g++", "-std=c++17", "-O1", "-Wall", "-Werror", str(HERE / "test_signin.cpp"), "-o", str(exe)], check=True)
        qr = Path(t) / "qr"
        qr.mkdir()
        out = subprocess.run([str(exe), str(qr)], cwd=t, check=True, capture_output=True, text=True).stdout
        print(out, end="")
        profile = (Path(t) / "signin-profile.bin").read_bytes()
        import wii_account
        user = {"uid": "0f8fad5b-d9cb-469f-a165-70867728950e", "playKey": "abcDEF123_-xyzabcDEF123_-xyzabcDEF123_-xyz0",
                "connectCode": "TEST#12", "displayName": "Tester"}
        expected = wii_account.encode(user, "Project+:0123456789abcdef0123456789abcdef")
        assert profile == expected, "bo-player.bin differs from the companion's"
        assert zlib.crc32(profile[:-4]) == int.from_bytes(profile[-4:], "big")
        print("PASS: bo-player.bin byte for byte the companion's (Link Wii)")
        check_qr(qr)


def check_qr(qr):
        checked = decoded = 0
        try:
            import segno
        except ImportError:
            segno = None
        try:
            import cv2, numpy
        except ImportError:
            cv2 = None
        for path in sorted(qr.glob("qr*.txt")):
            lines = path.read_text().splitlines()
            text, rows = lines[0], lines[1:]
            size = len(rows)
            if segno:
                # the smallest version that holds the text at level M, as the reference encoder picks it
                ref = segno.make(text, error="m", mode="byte", boost_error=False, micro=False)
                assert ref.version == (size - 17) // 4, f"QR for {text!r}: version {(size - 17) // 4}, reference {ref.version}"
                checked += 1
            if cv2:
                scale, quiet = 8, 4
                img = numpy.full(((size + 2 * quiet) * scale,) * 2, 255, numpy.uint8)
                for y, r in enumerate(rows):
                    for x, v in enumerate(r):
                        if v == "1":
                            img[(y + quiet) * scale:(y + quiet + 1) * scale, (x + quiet) * scale:(x + quiet + 1) * scale] = 0
                got, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
                assert got == text, f"decoded {got!r}, wanted {text!r}"
                decoded += 1
        print(f"PASS: QR versions as the reference encoder ({checked}), decoded by OpenCV to the same text ({decoded})")
        if not checked or not decoded:
            print("NOTE: segno or opencv-python-headless missing: QR only checked structurally")


if __name__ == "__main__":
    main()
