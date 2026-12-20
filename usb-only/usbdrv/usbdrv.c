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
#define UMS_GET_CAP     (UMS_BASE + 0x2)
#define UMS_READ        (UMS_BASE + 0x3)

#define SECT 512
#define BOUNCE_SECT 8
#define PAGE (BOUNCE_SECT*SECT)
#define CACHE 16

/* IOS may translate the vectors in-place. Use a dedicated MEM2 cache
 * line for each argument, one for vectors, and complete physical pages
 * for data so no DMA request straddles a 4 KiB boundary. */
typedef struct {
    u8 data[PAGE];
    u8 saved[CACHE][SECT];
    u32 args[16];
    IOVec vec[4];
    u32 tags[CACHE];
} Workspace;


static s32 g_fd = -1;
static const u32 white = 0xffffffff, red = 0xff0000ff;
static u32 g_base, g_sectors, g_seen_clean;
static Workspace *ws;
#define g_arg (ws->args)
#define g_vec (ws->vec)

static volatile s32 result;

static char message[] = "\n\n\n\n    BO USB ?";

static __attribute__((noreturn,noinline)) void fail(char phase)
{
    message[15] = phase;
    const u32 bg = phase=='P' ? 0x800080ff : red;
    OSFatal(&white, &bg, message);
    for (;;) {}
}

/* RSBE01 SDK: DVDPause is inlined at 801fb210. Set the same two flags
 * under the same interrupt lock. DVDResume starts the waiting queue again.
 * If the last command drains with an empty queue, stateReady clears
 * executing without setting PausingFlag. Wait on executing itself. */
#define Disable ((u32 (*)(void))0x801dcf10)
#define Restore ((void (*)(u32))0x801dcf38)
#define Resume ((void (*)(void))0x801fad44)
#define SleepTicks ((void (*)(unsigned long long))0x801e1a80)
#define Async ((s32 (*)(s32,u32,u32,u32,IOVec *,void (*)(s32,void *),void *))0x80212fac)
#define PENDING (-2147483647)
/* Drive activity is not a fault. Leave the Wii slot light under system control. */
static u32 now(void)
{
    u32 ticks;
    __asm__ volatile("mftb %0" : "=r"(ticks));
    return ticks;
}
static void completed(s32 status, void *context)
{
    (void)context;
    result = status;
}

static s32 request(u32 op, u32 inputs)
{
    volatile u32 *dvd;
    u32 start = now(), enabled = Disable();
    __asm__ volatile("addi %0,13,-0x3b1c" : "=r"(dvd));
    if (!enabled || dvd[0]) {
        Restore(enabled);
        fail('I');
    }
    dvd[0] = 1;
    if (!dvd[35]) dvd[1] = 1;
    Restore(enabled);
    while (dvd[35]) {
        if (now()-start >= 607500000u) fail('D');
        SleepTicks(60750);
    }
    result = PENDING;
    start = now();
    s32 r = Async(g_fd, op, inputs, 1, g_vec, completed, 0);
    if (!r) {
        while ((r = result) == PENDING) {
            u32 elapsed = now()-start;
            /* No cancellation primitive. Never resubmit an outstanding
             * transfer or return its DMA buffer to the game on timeout. */
            if (elapsed >= 607500000u) fail(inputs ? 'R' : 'C');
            if (elapsed > 12000) SleepTicks(12000);
        }
    }
    Resume();
    return r;
}

static const u8 *read_blocks(u32 lba, u32 n)
{
    u32 tries, slot=(lba^(lba>>5))&(CACHE-1);
    u8 *p=ws->data;

    if (n==1 && lba) {
        p=ws->saved[slot];
        if (ws->tags[slot]==lba) return p;
    }
    for (tries=0; tries<32; ++tries) {
        if (tries) SleepTicks(303750);
        /* IOS translates vector addresses in place. Rebuild on every try.
         * Separate the input words onto distinct cache lines. The SDK
         * flushes the vectors and invalidates output before callback. */
        g_arg[8]=lba; g_arg[0]=n;
        g_vec[0]=(IOVec){g_arg+8,4};
        g_vec[1]=(IOVec){g_arg,4};
        g_vec[2]=(IOVec){p,n*SECT};

        if (!request(UMS_READ,2)) {
            if (n==1 && lba) ws->tags[slot]=lba;
            return p;
        }
    }
    fail('E');
}

static u32 le32(const u8 *p)
{
    return p[0] | p[1]<<8 | p[2]<<16 | (u32)p[3]<<24;
}
static void usb_open(void)
{
    if (g_fd >= 0) return;
    s32 fd = *(volatile s32 *)0x80002ff4;
    if (*(volatile u32 *)0x80002ff0 != 0x55534232 || (u32)fd > 31)
        fail('F');
    g_fd = fd;
    static const u8 heaps[] = {6,5,0x2d,1};
    u32 i;
    for (i=0; i<sizeof heaps; ++i) {
        const u32 size=sizeof(Workspace)+PAGE-1;
        u32 p = (u32)HeapAlloc(heaps[i],size);
        if (p >= 0x90000000 && p <= 0x94000000-size) {
            ws = (Workspace *)((p+PAGE-1)&~(PAGE-1));
            break;
        }
    }
    if (!ws) fail('M');
    for (i=0; i<CACHE; ++i) ws->tags[i]=0;
    g_vec[0]=(IOVec){g_arg,4};
    s32 cap = request(UMS_GET_CAP,0);
    if (cap <= 0 || g_arg[0] != SECT) fail('V');
    g_sectors = cap;
    /* libfat can mount FAT32 even with a stale MBR type byte or no
     * partition table. Probe the BPB instead. Sector zero stays in
     * ws->data while nonzero LBAs use the single-sector cache. */
    const u8 *b=read_blocks(0,1);
    u32 base=0, count=g_sectors;
    for (i=446;;i+=16) {
        if (base<g_sectors && count-1<=g_sectors-base) {
            const u8 *p=base ? read_blocks(base,1) : b;
            u32 n=le32(p+32);
            if (*(const u16*)(p+510)==0x55aa && !p[11] && p[12]==2 &&
                p[13] && !p[17] && !p[18] && !*(const u16*)(p+22) &&
                n>=65525 && n<=count) {
                g_base=base;
                g_sectors=n<g_sectors-base ? n : g_sectors-base;
                return;
            }
        }
        if (i==510) fail('P');
        base=le32(b+i+8);
        count=le32(b+i+12);
    }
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
    usb_open();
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
    *done = 0;
    usb_open();
    if (block >= g_sectors || num > g_sectors-block) return 0x15;
    while (num) {
        u32 n = num > BOUNCE_SECT ? BOUNCE_SECT : num;
        const u8 *p=read_blocks(g_base+block,n);
        for (u32 i=0; i<n*SECT; ++i) buf[i]=p[i];
        if (!block && g_base) {
            buf[28]=buf[29]=buf[30]=buf[31]=0;
        }
        buf+=n*SECT;
        *done += n;
        block += n;
        num -= n;
    }
    return 0;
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
    usb_open();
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
    static const u32 funcs[] = {
        (u32)drv_init, (u32)drv_finalize, (u32)drv_mount, (u32)drv_unmount,
        (u32)drv_format, (u32)drv_read, (u32)drv_write, (u32)drv_info
    };
    for (u32 n=0; n<8; ++n) tbl[n]=funcs[n];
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
