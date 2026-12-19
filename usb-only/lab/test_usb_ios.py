"""Run the linked RSBE01 driver with fault-injected SDK calls (Unicorn 2.1.4)."""
from pathlib import Path
import struct
import sys
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_PPC, UC_MODE_PPC32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_LR, UC_PPC_REG_PC

HERE = Path(__file__).resolve().parents[1] / 'usbdrv'
sys.path.insert(0, str(HERE))
from package_gct import APP, array, PREFIX
EXTRA = array(APP / 'online_codes.h', 'extra')
IDLE = EXTRA + array(APP / 'online_codes.h', 'idle')
SDA, END = 0x805b0000, 0x80010000
DVD = SDA - 0x3b1c
TABLE = 0x8041f3b8
DISK, BUF, DONE = 0x80601000, 0x80610000, 0x80602000
ASYNC, SYNC = 0x80212fac, 0x80213090


def run(folder, mode, old=False, extra=EXTRA[:8]):
    u = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
    for addr, size in [(0x80000000, 0x1800000), (0x90000000, 0x800000), (0xcd000000, 4096)]:
        u.mem_map(addr, size)
    def read(a):
        return int.from_bytes(u.mem_read(a, 4), 'big')
    def write(a, v):
        u.mem_write(a, struct.pack('>I', v & 0xffffffff))
    def put(i, v):
        u.reg_write(UC_PPC_REG_0+i, v & 0xffffffff)
    def get(i):
        return u.reg_read(UC_PPC_REG_0+i)
    with (folder/'usbdrv.elf').open('rb') as f:
        elf = ELFFile(f)
        blobs = [(s['sh_addr'], s.data()) for s in
                 (elf.get_section_by_name('.blobA'), elf.get_section_by_name('.blobB'))]
    tail = (folder/'usbfs_codes.bin').read_bytes()
    assert tail.endswith(blobs[0][1]+blobs[1][1])
    # Place the installer at the same address as the launcher cache.
    codes = b'' if old else extra
    offset = len(codes)
    u.mem_write(0x80566528+PREFIX, codes+tail)
    put(13, SDA)
    write(0x80002ff0, 0 if mode=='marker' else 0x55534232)
    write(0x80002ff4, 4)
    clock = calls = resumed = 0
    pending=[]
    if mode in ('wrap','late_timeout'):
        clock=0xf0000000
    reads, stop = [], []
    if mode in ('overlap','busy'):
        write(DVD+140, 0x80603300)
    def complete(fn, context, status):
        # Run the linked PowerPC callback, then return zero at the SDK
        # call site. The SleepTicks return value is unused.
        put(3,status)
        put(4,context)
        write(0x80010100,0x38600000)
        write(0x80010104,0x4e800020)
        returns[0]=u.reg_read(UC_PPC_REG_LR)
        u.reg_write(UC_PPC_REG_LR,0x80010100)
        u.reg_write(UC_PPC_REG_PC,fn)
    def hook(uc, a, size, data):
        nonlocal clock, calls, resumed
        if a==0x801db7e8:
            stop.append(bytes(u.mem_read(get(5),64)).split(b'\0')[0].decode().lstrip())
            u.emu_stop()
        elif a==0x800249e4:
            if not old:
                assert 4096 < get(4) < 20480
                u.mem_write(0x90100001,b'\xac'*get(4))
            put(3, {'oom':0, 'mem1':0x80710000}.get(mode,0x90100001))
        elif a==0x801dcf10:
            put(3, 0 if mode=='irq' else 1)
        elif a==0x801fad44:
            assert read(DVD)==1 and not pending
            write(DVD,0)
            write(DVD+4,0)
            resumed+=1
            if mode=='overlap':
                write(DVD+140,0x80603300)
        elif a==0x801e1a80:
            if mode=='overlap':
                write(DVD+140,0)
            if pending:
                assert read(DVD)==1
                pending[0]-=1
                if pending[0]==0:
                    complete(*pending[1:])
                    pending.clear()
        elif a in (SYNC,ASYNC):
            assert not pending
            calls+=1
            op,v=get(4),get(7)
            if a==ASYNC:
                assert read(DVD)==1 and not read(DVD+140)
                assert get(3)==4 and get(6)==1
            if op==0x554d5302:
                write(read(v),512)
                status=0 if mode=='cap' else (36224+241791615 if mode=='last_lba' else 250069680)
                hang=mode=='cap_timeout'
            else:
                assert op==0x554d5303 and get(5)==2
                lba,n,p=read(read(v)),read(read(v+8)),read(v+16)
                reads.append((lba,n))
                assert 0<n<=8 and read(v+20)==512*n
                if not old:
                    assert not any(x%32 for x in (v,read(v),read(v+8),p))
                    assert all(0x90100001 <= x < 0x901040c1 for x in (v,read(v),read(v+8),p))
                    assert p//4096==(p+512*n-1)//4096
                    assert len({v,read(v),read(v+8),p})==4
                hang=(mode in ('first','late_timeout') or (mode=='later' and len(reads)==3) or
                      (mode=='overlap' and read(DVD+140)!=0))
                status=int(mode=='fail' or (mode=='recover' and len(reads)<32)
                           or (mode=='align' and read(v+8)%32!=0))
                if not hang and not status:
                    buf=bytearray((lba+i//512)%256 for i in range(n*512))
                    if not lba:
                        buf[450]=7 if mode=='stale_type' else 12
                        buf[510:512]=b'\x55\xaa'
                        struct.pack_into('<II',buf,454,36224,0xffffffff if mode=='bounds' else 241791616)
                        if mode=='second':
                            buf[466:482]=buf[450:466]
                            struct.pack_into('<II',buf,454,2048,2048)
                    if lba==36224 and mode!='invalid_bpb':
                        buf[11:14]=b'\x00\x02\x40'
                        buf[17:19]=buf[22:24]=b'\x00\x00'
                        struct.pack_into('<I',buf,32,241791616)
                        buf[510:512]=b'\x55\xaa'
                    u.mem_write(p,bytes(buf))
                # The SDK translates the vectors. Retries must rebuild them.
                for off in (0,8,16):
                    write(v+off,read(v+off)&0x3fffffff)
            if a==SYNC:
                if hang:
                    stop.append('IOS pending')
                    u.emu_stop()
                put(3,status)
            elif op==0x554d5303 and mode=='rejected':
                put(3,-4)
            elif hang:
                put(3,0)
            elif mode in ('delayed','wrap'):
                pending[:]=[4,get(8),get(9),status]
                put(3,0)
            else:
                complete(get(8),get(9),status)
        elif a==0x80010100:
            u.reg_write(UC_PPC_REG_LR,returns[0])
        elif a in timers:
            clock+=50000000
            put((read(a)>>21)&31,clock)
            u.reg_write(UC_PPC_REG_PC,a+4)

    returns=[0]
    timers=set()
    for start,b in blobs:
        for i in range(0,len(b),4):
            if int.from_bytes(b[i:i+4],'big')&0xfc1fffff in (0x7c0c42a6,0x7c0c42e6):
                timers.add(start+i)
    for a in [SYNC,ASYNC,0x800249e4,0x801db7e8,0x801dcf10,0x801dcf38,0x801fad44,0x801e1a80,0x80010100,*timers]:
        write(a,0x4e800020)
        u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    def call(a,*args):
        put(1,0x817f0000)
        for i,x in enumerate(args): put(3+i,x)
        u.reg_write(UC_PPC_REG_LR,END)
        u.emu_start(a,END,count=3000000)
        assert stop or u.reg_read(UC_PPC_REG_PC)==END,hex(u.reg_read(UC_PPC_REG_PC))
        return get(3)
    call(0x80566528+PREFIX+8+offset)
    assert call(read(TABLE),DISK)==0
    mount=call(read(TABLE+8),DISK)
    if not stop:
        assert mount==0
        rc=call(read(TABLE+20),DISK,BUF,7,17,DONE)
        if rc and not stop: return 'read failure',len(reads)
    if stop: return stop[0],len(reads)
    assert read(DONE)==17 and reads[-3:]==[(36231,8),(36239,8),(36247,1)]
    assert bytes(u.mem_read(BUF,17*512))==b''.join(bytes([(36231+i)%256])*512 for i in range(17))
    assert call(read(TABLE+24),DISK,BUF,7,1,DONE)==0 and read(DONE)==1
    if not old:
        assert calls==resumed and read(DVD)==0 and not pending
        if mode=='last_lba':
            assert call(read(TABLE+20),DISK,BUF,241791615,1,DONE)==21
            return 'OK',len(reads)
        # Read exactly the last accessible sector, then the FAT boot sector.
        assert call(read(TABLE+20),DISK,BUF,241791615,1,DONE)==0 and read(DONE)==1
        assert reads[-1]==(36224+241791615,1)
        assert call(read(TABLE+20),DISK,BUF,0,1,DONE)==0 and read(DONE)==1
        assert (36224,1) in reads and read(BUF+28)==0 and read(BUF+32)==int.from_bytes(struct.pack("<I",241791616),"big")
        assert calls==resumed and not pending
        before=calls
        assert call(read(TABLE+20),DISK,BUF,241791615,2,DONE)==21 and read(DONE)==0
        assert call(read(TABLE+20),DISK,BUF,0xffffffff,2,DONE)==21 and read(DONE)==0
        assert calls==before
        # A second boot-sector read must hit the small-sector cache.
        assert call(read(TABLE+20),DISK,BUF,0,1,DONE)==0 and read(BUF+28)==0
        assert calls==before
        if mode=='cache':
            # First and last fit in one page. An intervening sector with the
            # same cache index must displace the old bytes.
            for block in [1,2,3,4,5,6,7,8,9,10,1,17,1,2,200,10]:
                assert call(read(TABLE+20),DISK,BUF,block,1,DONE)==0 and read(DONE)==1
                assert bytes(u.mem_read(BUF,512))==bytes([(36224+block)%256])*512
            assert calls-before<16 and reads[-1][0] in (36234,36424)
            assert call(read(TABLE+20),DISK,BUF,0,8,DONE)==0 and read(BUF+28)==0
            assert bytes(u.mem_read(BUF+512,512))==bytes([129])*512
            assert call(read(TABLE+20),DISK,BUF,17,1,DONE)==0 and read(BUF)==0x91919191
    return 'OK',len(reads)


if __name__=='__main__':
    expected={'stale_type':'OK','second':'OK','last_lba':'OK','invalid_bpb':'P','cache':'OK','normal':'OK','overlap':'OK','align':'OK','recover':'OK','first':'R','later':'R',
              'busy':'D','irq':'I','marker':'F','cap_timeout':'C','cap':'V',
              'fail':'E','oom':'M','delayed':'OK','wrap':'OK','late_timeout':'R','rejected':'E','mem1':'M','bounds':'P'}
    for mode,code in expected.items():
        old=run(Path(sys.argv[1]),mode,True) if len(sys.argv)>1 and mode not in ('cache','delayed','wrap','late_timeout','rejected') else '-'
        new=run(HERE,mode)
        assert run(HERE,mode,extra=IDLE)==new, "different result in BO_IDLE_LAB"
        assert run(HERE,mode,extra=EXTRA)==new, "different result in BO_COSTUME_LAB"
        print(mode,old,'=>',new,flush=True)
        assert new[0].startswith('OK' if code=='OK' else 'BO USB '+code)
        totals=dict(first=1,later=3,fail=32,recover=37,late_timeout=1,rejected=32)
        if mode in totals: assert new[1]==totals[mode]
