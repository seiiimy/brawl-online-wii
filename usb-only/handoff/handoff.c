/* Brawl Online for Wii: USB fd hand-off for the USB-only Project+ loader (loader_usb.dol,
 * sha256 3f14eb50...). The app patches this into the loader in memory before booting it
 * (console/start.h), over neek-only messages at 0x80CF9E00, and points the existing hook's call
 * (0x80CF97DC) here instead of the old store routine.
 *
 * The old routine called USBStorage2_Init(0) and stored the loader's fd variable. Init returns
 * without opening anything while the port flag (0x80D58910) is set, and USBStorage2_Deinit sets
 * the variable to -1 without clearing that flag; the game-cIOS reload (Brawl on USB WBFS) also
 * closes fds opened before it. So the game could get -1 or a dead fd: usbdrv fell back to the
 * disc's common2.pac and Brawl crashed at 800264EC (DAR 20) on real Wiis.
 *
 * Now: keep the loader's fd only if UMS_GET_CAPACITY answers with 512-byte sectors; else clear the
 * flag and run Init again; else probe fds 0..31 for the live /dev/usb2 UMS fd. Store "USB2"+fd at
 * 0x80002FF0 only for a fd that answered. 0x80002FF8 is P+ scratch: never written here.
 *
 * Then: libogc's USB_Deinitialize (0x80C87AC8), run by the loader just before it jumps to the game,
 * sends SHUTDOWN (ioctl 2) to and closes the fds its ven and hid hosts got under the old IOS
 * (structs at r13+1212 / r13+1216, fd at +768). The game-cIOS reload invalidated those fds, and
 * under IOS 249 the UMS fd gets the same number as the stale hid fd (4): Deinit shut down and closed
 * the USB drive, Brawl reopened /dev/di as fd 4, and usbdrv sent UMS commands to the disc drive
 * ("An error has occurred" on real Wiis with Brawl on USB WBFS; seen in the lab Dolphin streaming
 * WBFS). A host fd equal to the handed-over fd is stale by definition: set it to -1 so Deinit skips it. */
typedef unsigned int u32; typedef int s32; typedef unsigned char u8;
#define FDVAR (*(volatile s32 *)0x80D2B3E8)
#define FLAG0 (*(volatile u8 *)0x80D58910)
#define INIT ((s32 (*)(u32))0x80BD1AC4)
#define GETCAP ((s32 (*)(u32, u32 *))0x80BD1A44)
__attribute__((noinline)) static int answers(void) {
    u32 sector = 0;
    s32 n = GETCAP(0, &sector);
    return n > 0 && sector == 512;
}
void handoff(void) {
    volatile u32 *mark = (volatile u32 *)0x80002FF0;
    s32 saved = FDVAR;
    if (!(saved >= 0 && answers())) {
        FLAG0 = 0;
        FDVAR = -1;
        INIT(0);
        if (!(FDVAR >= 0 && answers())) {
            s32 fd;
            for (fd = 0; fd < 32; fd++) {
                FDVAR = fd;
                if (answers()) break;
            }
            if (fd == 32) FDVAR = saved;
        }
    }
    if (FDVAR >= 0 && answers()) {
        u32 sda, i;
        __asm__ volatile("mr %0,13" : "=r"(sda));
        for (i = 0; i < 2; i++) {
            u32 host = *(volatile u32 *)(sda + 1212 + 4 * i);
            if (((host >= 0x80000000 && host < 0x81800000) || (host >= 0x90000000 && host < 0x94000000))
                && *(volatile s32 *)(host + 768) == FDVAR)   /* libogc iosAlloc: MEM2 */
                *(volatile s32 *)(host + 768) = -1;
        }
        mark[0] = 0x55534232; mark[1] = (u32)FDVAR;
    }
    else { mark[0] = 0x55534245; mark[1] = (u32)-1; }   /* "USBE": usbdrv treats it as missing */
    __asm__ volatile("dcbf 0,%0; sync" ::"r"(mark) : "memory");
}
