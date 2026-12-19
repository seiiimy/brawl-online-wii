ENTRY(usbfs_install)
SECTIONS
{
  . = 0x803EE1A0;
  .blobA : {
    *(.text.usbfs_install)
    *(.text.drv_*)
    *(.text.get_cap)
    *(.text.dc_*)
    *(.text.copy)
    *(.text.usb_open)
    *(.text.fatal)
    *(.text.hex8)
    *(.text.pause5ms)
    . = ALIGN(32);
  }
  ASSERT(. <= 0x803EE8E0, "region A overflow")
  . = 0x803EE9A0;
  .blobB : {
    *(.text*)
    *(.rodata*)
    *(.data*)
    *(.sdata*)
    *(.sbss*)
    *(.bss*)
    *(COMMON)
    . = ALIGN(32);
  }
  ASSERT(. <= 0x803EEEB4, "region B overflow")
  /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) }
}

