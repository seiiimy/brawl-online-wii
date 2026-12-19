/* USB block driver for Brawl's PrFILE2 FAT layer (the game's "sd:" drive).
 *
 * Replaces the 8 entries of the SD driver function table at 0x8041F3B8 (pfd_sddrv: init, finalize,
 * mount, unmount, format, physical_read, physical_write, get_disk_info).  All FA* calls (Project+'s
 * File Patch Code, Syriinge sy_core plugin loading, BOOST.GCT, replays) then read the first FAT32
 * partition of the USB drive instead of the SD card.
 *
 * Disk access: UMS ioctls (d2x ehcmodule) on the /dev/usb2 fd the patched loader left open (the
 * game cannot open it itself: d2x stealth), shared with the cIOS game streaming.
 *
 * Linked at 0x803EE1A0 over the original SD driver code (dead once the table is replaced);
 * 0x803EE8E0 (driver table installer) and 0x803EE908 (insert check) stay untouched.
 */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef int s32;

typedef struct { void *base; u32 len; } IOVec;

#define IOS_Ioctlv  ((s32 (*)(s32, u32, u32, u32, IOVec *))0x80213090)
#define OSReport    ((void (*)(const char *, ...))0x801d8600)
#define OSFatal     ((void (*)(const u32 *, const u32 *, const char *))0x801db7e8)
#define HeapAlloc   ((void *(*)(u32, u32))0x800249e4)   /* gfHeapManager::alloc(HeapType, size) */
#define NotifyInsert ((void (*)(void *))0x803d80c4)     /* pdm media-insert notification */

/* Original SD driver state block (pfd_sddrv), kept consistent for 0x803EE908. */
#define SDS ((volatile u32 *)0x80599680)
#define SD_FLAGS   SDS[0]
#define SD_BLKSZ   SDS[1]
#define SD_PDISK   SDS[3]
#define SD_INSERT  SDS[4]
#define SD_REMOVED SDS[5]
#define SD_CACHED  (*(volatile u8 *)0x80599698)

#define UMS_BASE (('U' << 24) | ('M' << 16) | ('S' << 8))
#define UMS_INIT        (UMS_BASE + 0x1)
#define UMS_GET_CAP     (UMS_BASE + 0x2)
#define UMS_READ        (UMS_BASE + 0x3)
#define UMS_WRITE       (UMS_BASE + 0x4)

#define SECT 512
#define BOUNCE_SECT 8    /* v40: 4 KiB per UMS read = d2x MAX_TRANSFER_SIZE (Seimy R50) */


static s32 g_fd = -1;
static const u32 g_white = 0xffffffff, g_red = 0xff0000ff;
static char g_msg[64];

/* v38: on real Wiis a failure here used to end as a black screen or the 800264EC crash with
 * nothing to read. Show the reason on the TV instead (Brawl's OSFatal, as Seimy's diagnostic
 * builds did): "BO USB <what> <a> <b> <c>" in hex. */
static void hex8(char *o, u32 v)
{
    int i;
    for (i = 7; i >= 0; i--, v >>= 4)
        o[i] = "0123456789ABCDEF"[v & 15];
}
static void fatal(const char *what, u32 a, u32 b, u32 c)
{
    char *o = g_msg;
    const char *s = "BO USB ";
    while (*s)
        *o++ = *s++;
    while (*what)
        *o++ = *what++;
    hex8(o + 1, a);
    hex8(o + 10, b);
    hex8(o + 19, c);
    o[0] = o[9] = o[18] = ' ';
    o[27] = 0;
    OSFatal(&g_white, &g_red, g_msg);
}
/* about 5 ms on the time base (243 MHz bus / 4) */
static void pause5ms(void)
{
    u32 s, n;
    __asm__ volatile("mftb %0" : "=r"(s));
    do
        __asm__ volatile("mftb %0" : "=r"(n));
    while (n - s < 303750);
}
static u32 g_base;          /* first sector of the FAT32 volume: Brawl's PrFILE2 sees the volume itself */
static u32 g_seen_clean;   /* saw the zeroed driver state once (guards against pre-boot garbage) */
static u32 g_sectors;
static u8 *g_bounce;
static u32 g_arg[16] __attribute__((aligned(32)));  /* [0]=sector size, [8]=lba, [12]=count */
static IOVec g_vec[3] __attribute__((aligned(32)));

static void dc_flush(void *p, u32 n)
{
    u32 a = (u32)p & ~31u, e = (u32)p + n;
    for (; a < e; a += 32) __asm__ volatile("dcbf 0,%0" ::"r"(a));
    __asm__ volatile("sync");
}
static void dc_inval(void *p, u32 n)
{
    u32 a = (u32)p & ~31u, e = (u32)p + n;
    for (; a < e; a += 32) __asm__ volatile("dcbi 0,%0" ::"r"(a));
    __asm__ volatile("sync");
}
static void copy(u8 *d, const u8 *s, u32 n)
{
    while (n--) *d++ = *s++;
}

static s32 get_cap(void)
{
    g_arg[0] = 0;
    g_vec[0].base = &g_arg[0];
    g_vec[0].len = 4;
    return IOS_Ioctlv(g_fd, UMS_GET_CAP, 0, 1, g_vec);
}

static int xfer(int write, u8 *buf, u32 block, u32 num, u32 *done);
static int usb_open(void)
{
    s32 fd, n;
    if (g_fd >= 0)
        return 0;
    /* d2x cIOS refuses IOS_Open("/dev/usb2") while a game runs. The patched loader leaves its
     * UMS fd open (UMS_INIT already sent) and hands it over at 0x80002FF0: "USB2", fd. */
    fd = *(volatile s32 *)0x80002FF4;
    if (*(volatile u32 *)0x80002FF0 != 0x55534232 || fd < 0 || fd > 31)
        fatal("no USB from loader", *(volatile u32 *)0x80002FF0, fd, 0);
    g_fd = fd;
    n = get_cap();
    if (n <= 0 || g_arg[0] != SECT)
        fatal("capacity", fd, n, g_arg[0]);
    g_sectors = (u32)n;
    if (!g_bounce) {
        static const u8 heaps[] = {6, 5, 0x2d, 1};   /* Network, Sound, GameGlobal, SystemFW */
        u32 i;
        u8 *p = 0;
        for (i = 0; i < sizeof(heaps); i++) {
            p = (u8 *)HeapAlloc(heaps[i], BOUNCE_SECT * SECT + 32);
            if (p && ((u32)p >> 28) == 9)              /* MEM2: the cIOS DMAs straight into it */
                break;
        }
        g_bounce = (u8 *)(((u32)p + 31) & ~31u);
    }
    /* Real Wiis crashed at 800264EC with Project+ on USB: PrFILE2 did not mount the drive through
     * its partition table (Seimy's hardware tests read common2.pac only once the driver exposed
     * the FAT32 volume directly). Find the first FAT32 partition here and present that volume;
     * a drive without a partition table (boot sector at 0, "FAT3" at 82) stays at 0. */
    if (g_bounce && !g_base) {
        u8 *b = g_bounce + (BOUNCE_SECT - 1) * SECT, *e;
        u32 i;
        if (xfer(0, b, 0, 1, 0) != 0) {
            g_fd = -1;
            return -1;
        }
        for (i = 0, e = b + 446; i < 4 && !(b[82] == 'F' && b[85] == '3'); i++, e += 16)
            if (e[4] == 0x0B || e[4] == 0x0C) {
                g_base = e[8] | e[9] << 8 | e[10] << 16 | (u32)e[11] << 24;
                g_sectors = e[12] | e[13] << 8 | e[14] << 16 | (u32)e[15] << 24;
                break;
            }
    }
    /* v40: three slot-light blinks when the in-game driver has the USB: proves the driver ran
     * and the light is visible before any read can hang. */
    for (n = 0; n < 6; n++) {
        *(volatile u32 *)0xCD0000C0 ^= 0x20;
        for (fd = 0; fd < 60; fd++)
            pause5ms();
    }
    return 0;
}

static int xfer(int write, u8 *buf, u32 block, u32 num, u32 *done)
{
    u32 ok = 0;
    if (done)
        *done = 0;
    if (usb_open() != 0 || !g_bounce)
        return 0x15;
    while (ok < num) {
        u32 n = num - ok;
        s32 r;
        if (n > BOUNCE_SECT)
            n = BOUNCE_SECT;
        g_arg[8] = g_base + block + ok;
        g_arg[12] = n;
        g_vec[0].base = &g_arg[8];
        g_vec[0].len = 4;
        g_vec[1].base = &g_arg[12];
        g_vec[1].len = 4;
        g_vec[2].base = g_bounce;
        g_vec[2].len = n * SECT;
        /* d2x's ehcmodule answers UMS_READ/WRITE_SECTORS with !USBStorage_*_Sectors(): 0 on
         * success, 1 on a failed transfer (source/ehci-module/loop.c), negative only for IPC
         * errors. Until v31 only r < 0 counted as an error, so a failed read (likelier while
         * the cIOS streams Brawl from the same drive) was used as data: Project+ missed its
         * common2.pac and Brawl crashed at 800264EC. Any nonzero result fails; reads are
         * retried twice with the vectors rebuilt; writes are never retried. */
        if (write && block + ok == 0) {    /* never rewrite the volume boot sector */
            ok++;
            continue;
        }
        {
            /* d2x can fail a read while it also streams Brawl from the same drive: up to 32
             * tries, 5 ms apart, then the reason on screen (a failed read used to leave
             * Project+ waiting on a black screen). */
            u32 tries = 0;
            do {
                if (tries)
                    pause5ms();
                g_arg[8] = g_base + block + ok;
                g_arg[12] = n;
                g_vec[0].base = &g_arg[8];
                g_vec[0].len = 4;
                g_vec[1].base = &g_arg[12];
                g_vec[1].len = 4;
                g_vec[2].base = g_bounce;
                g_vec[2].len = n * SECT;
                dc_flush(g_bounce, n * SECT);
                /* v39: the disc slot light is on exactly while a USB read is inside IOS
                 * (Broadway GPIO out, bit 5). On a black screen: solid = IOS never answered,
                 * flicker = still loading, never lit = driver not used, dark after flicker =
                 * reads done and the hang is elsewhere. */
                *(volatile u32 *)0xCD0000C0 |= 0x20;
                r = IOS_Ioctlv(g_fd, UMS_READ, 2, 1, g_vec);
                *(volatile u32 *)0xCD0000C0 &= ~0x20u;
                dc_inval(g_bounce, n * SECT);
            } while (r != 0 && ++tries < 32);
        }
        if (r != 0)
            fatal("read error", (u32)r, g_base + block + ok, n);
        if (!write) {
            if (block + ok == 0 && g_base)  /* the volume's hidden sectors: 0 as seen by PrFILE2 */
                g_bounce[28] = g_bounce[29] = g_bounce[30] = g_bounce[31] = 0;
            copy(buf + ok * SECT, g_bounce, n * SECT);
        }
        ok += n;
    }
    if (done)
        *done = ok;
    return 0;
}

/* ---- PrFILE2 driver entry points (return 0 on success) ---- */
static int drv_init(void *p_disk)
{
    if (!p_disk)
        return 1;
    SD_BLKSZ = SECT;
    SD_PDISK = (u32)p_disk;
    SD_INSERT = 1;      /* reported present; mount fails cleanly if the drive is missing */
    SD_REMOVED = 0;
    SD_CACHED = 1;
    SD_FLAGS |= 5;
    return 0;
}
static int drv_finalize(void *p_disk)
{
    (void)p_disk;
    return 0;
}
static int drv_mount(void *p_disk)
{
    if (!p_disk)
        return 1;
    SD_REMOVED = 0;
    if (usb_open() != 0)
        return 0x15;
    SD_FLAGS |= 2;
    return 0;
}
static int drv_unmount(void *p_disk)
{
    (void)p_disk;
    SD_FLAGS &= ~2u;
    return 0;
}
static int drv_format(void *p_disk, const u8 *param)
{
    (void)p_disk;
    (void)param;
    return 1;
}
static int drv_read(void *p_disk, u8 *buf, u32 block, u32 num, u32 *done)
{
    if (!p_disk || !buf || !done)
        return 1;
    return xfer(0, buf, block, num, done);
}
/* v37: the USB is read-only inside the game. PrFILE2 writes a directory sector each time
 * Project+ opens a file (last-access dates: pf/system, pf/plugins, pf/menu...). On Seimy's Wii a
 * game-side write through the cIOS stopped Brawl at a black screen with no exception (her W46
 * test stopped on such a write; v36 went black after the 800264EC crash was gone). Project+ only
 * needs to read, so writes are reported done and never reach the drive: nothing on the USB is
 * ever changed by the game (replays and saves made in game are not kept). */
static int drv_write(void *p_disk, const u8 *buf, u32 block, u32 num, u32 *done)
{
    (void)block;
    if (!p_disk || !buf || !done)
        return 1;
    *done = num;
    return 0;
}
static int drv_info(void *p_disk, u8 *info)
{
    if (!p_disk || !info)
        return 1;
    if (usb_open() != 0)
        return 0x15;
    *(u32 *)(info + 0x0) = g_sectors;   /* total sectors */
    *(u16 *)(info + 0x4) = 0;           /* cylinders */
    info[6] = 0;                        /* heads */
    info[7] = 0;                        /* sectors per track */
    *(u16 *)(info + 0x8) = SECT;        /* bytes per sector */
    *(u32 *)(info + 0xc) = 4;           /* media attributes, as the SD driver reports */
    *(u32 *)(info + 0x10) = 0;
    return 0;
}

/* Called from the code handler (may be interrupt context: no IOS calls here). */
void usbfs_install(void)
{
    volatile u32 *tbl = (volatile u32 *)0x8041f3b8;
    tbl[0] = (u32)drv_init;
    tbl[1] = (u32)drv_finalize;
    tbl[2] = (u32)drv_mount;
    tbl[3] = (u32)drv_unmount;
    tbl[4] = (u32)drv_format;
    tbl[5] = (u32)drv_read;
    tbl[6] = (u32)drv_write;
    tbl[7] = (u32)drv_info;
    if (!(SD_FLAGS & 1) && !SD_PDISK) {
        g_seen_clean = 1;
        return;
    }
    /* SD driver already attached with no card: report the USB drive as inserted, once. */
    if (g_seen_clean && (SD_FLAGS & 1) && SD_PDISK && !SD_INSERT) {
        SD_INSERT = 1;
        SD_REMOVED = 0;
        SD_CACHED = 1;
        NotifyInsert((void *)SD_PDISK);
    }
}
