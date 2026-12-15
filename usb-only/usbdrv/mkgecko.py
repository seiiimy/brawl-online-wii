"""Assemble stub.s (with the blobs) and wrap it as one Gecko C0 code."""
import subprocess, sys, struct
B = 'C:/msys64/clang64/bin/'
a, b, out_bin, out_txt = sys.argv[1:5]
subprocess.run([B + 'clang.exe', '--target=powerpc-unknown-eabi', '-c', 'stub.s', '-o', 'stub.o'], check=True)
subprocess.run([B + 'llvm-objcopy.exe', '-O', 'binary', '--only-section=.text', 'stub.o', 'stub.bin'], check=True)
code = open('stub.bin', 'rb').read()
assert code.endswith(open(b, 'rb').read())
term = bytes.fromhex('E000000080008000F000000000000000')
cut = code.index(term)
assert cut % 8 == 0
# C0 covers only the installer; the GCT's own E0/F0 terminator lines follow, then the blobs.
gecko = struct.pack('>II', 0xC0000000, cut // 8) + code
open(out_bin, 'wb').write(gecko)
with open(out_txt, 'w') as f:
    f.write('USB drive instead of SD (PrFILE driver swap)\n')
    for i in range(0, len(gecko), 8):
        f.write('%08X %08X\n' % struct.unpack('>II', gecko[i:i + 8]))
print('tail:', len(gecko), 'bytes; installer', cut, 'bytes')
