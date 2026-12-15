# Gecko C0 installer: copies the USB driver blobs over the dead SD driver code when missing
# (flushing the data cache and invalidating the instruction cache), then calls
# usbfs_install every pass (driver table + late insert notification).
  .text
  .globl _start
_start:
  stwu 1,-0xA0(1)
  mflr 0
  stw 0,0xA4(1)
  stmw 3,0x10(1)
  mfmsr 30                  # copy + table swap with interrupts off, so no thread can call
  rlwinm 3,30,0,17,15       # the driver table between the two
  mtmsr 3
  isync
  bl 1f
flag:
  .long 0
1:
  mflr 31
  # (Re)copy whenever the blobs are not in place: the first code handler pass can run before the
  # game's main.dol is loaded over that range.
  lis 3,0x803F
  lwz 4,-0x1E60(3)          # 0x803EE1A0
  lwz 5,blobA-flag(31)
  cmpw 4,5
  bne 5f
  lwz 4,(0x803EE1A0+blobA_end-blobA-4)-0x803F0000(3)
  lwz 5,blobA_end-flag-4(31)
  cmpw 4,5
  bne 5f
  lwz 4,-0x1660(3)          # 0x803EE9A0
  lwz 5,blobB-flag(31)
  cmpw 4,5
  bne 5f
  lwz 4,-0x165C(3)          # 0x803EE9A4 (blob B starts with code; its tail is live data)
  lwz 5,blobB-flag+4(31)
  cmpw 4,5
  beq 2f
5:
  lis 3,0x803E
  ori 3,3,0xE1A0
  addi 4,31,blobA-flag
  li 5,(blobA_end-blobA)/4
  bl copyfl
  lis 3,0x803E
  ori 3,3,0xE9A0
  addi 4,31,blobB-flag
  li 5,(blobB_end-blobB)/4
  bl copyfl
2:
  lis 12,0x803E
  ori 12,12,0xE1A0
  mtctr 12
  bctrl
  mtmsr 30
  isync
  lmw 3,0x10(1)
  lwz 0,0xA4(1)
  mtlr 0
  addi 1,1,0xA0
  blr
copyfl:
  mtctr 5
  addi 3,3,-4
  addi 4,4,-4
3:
  lwzu 6,4(4)
  stwu 6,4(3)
  dcbst 0,3
  sync
  icbi 0,3
  bdnz 3b
  sync
  isync
  blr
  .balign 8
code_end:
  # GCT terminator lines: the code handler stops here, the blobs below are only data
  # (copied with the file; the game may reuse that memory once they are installed).
  .long 0xE0000000, 0x80008000, 0xF0000000, 0x00000000
blobA:
  .incbin "blobA.bin"
blobA_end:
blobB:
  .incbin "blobB.bin"
blobB_end:
