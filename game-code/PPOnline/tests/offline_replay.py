"""Offline only. Compare a corrected input branch with a clean emulated match."""
from pathlib import Path
import re
import subprocess


def measure(c,brawl,tmp,max_depth,attack,sweep=False,port=0):
    c.pause()
    for p in range(2):
        c.pad_set(p)
    c.frame_advance(12)
    state=Path(tmp)/"private.sav"
    c.save_state(state)

    # Upstream spelling of the P+ 3.2.1 heap names.
    selected={"System","Fighter1Resoruce","Fighter2Resoruce","Fighter1Resoruce2",
              "Fighter2Resoruce2","FighterTechqniq","FighterEffect"}

    def spans():
        items=[(h.start,h.size) for h in brawl.read_heap_table(c.read_mem)
               if h.name in ("Fighter1Instance","Fighter2Instance")]
        if len(items)!=2 or any(n!=335872 or not brawl.is_mem_addr(a,n) for a,n in items):
            raise RuntimeError("unexpected fighter layout")
        src=(Path(__file__).resolve().parents[1]/"include/wii/static_regions.h").read_text()
        static=[(int(a,16),int(n,16)) for a,n in re.findall(r"\{(0x\w+),(0x\w+)\}",src)]
        # Leave the code-embedded P+ variable alone.
        static.remove((0x807824d4,4))
        if len(static)!=45 or any(a<0x80494000 or a+n>0x805bd000 for a,n in static):
            raise RuntimeError("unexpected static layout")
        pad=c.read_u32(brawl.PAD_SYSTEM_PTR)
        if pad!=0x805bacc0:
            raise RuntimeError(f"unexpected pad base {pad:x}")
        others={h.name:(h.start,h.size) for h in brawl.read_heap_table(c.read_mem)
                if h.name in selected and h.size>0 and brawl.is_mem_addr(h.start,h.size)}
        if set(others)!=selected:
            raise RuntimeError("missing game state")
        regions=sorted(items+static+[(brawl.GAME_FRAME,0x18),(pad+0x40,0x200)]+list(others.values()))
        if any(a+n>x for (a,n),(x,_) in zip(regions,regions[1:])):
            raise RuntimeError("overlapping regions")
        return regions

    def observe():
        players=brawl.read_players(c.read_mem)
        if len(players)!=2 or any(p.x is None or p.action is None for p in players):
            raise RuntimeError("expected two active fighters")
        row={f"p{i}.{k}":v for i,p in enumerate(players) for k,v in vars(p).items()}
        counters=brawl.read_frame_counters(c.read_mem)
        for k in ("game_frame","persistent"):
            row[k]=counters[k]
        row["rng"]=tuple(c.read_u32(a) for a in (0x805a00bc,0x805a0424,0x8059ff58,0x8059c668))
        return row

    def advance(correct,count,capture=None):
        if action:
            c.pad_set(port,buttons=["X" if correct else "A"],main=(250 if correct else 8,128))
        else:
            c.pad_set(port,main=(185 if correct else 71,128))
        c.pad_set(1-port)
        rows=[]
        for i in range(count):
            if not correct and count>=5 and i==count-2:
                c.pad_set(port)
            counters=brawl.read_frame_counters(c.read_mem)
            prior=counters["game_frame"]
            for _ in range(20):
                c.frame_advance()
                if brawl.read_frame_counters(c.read_mem)["game_frame"]!=prior:
                    break
            rows.append(observe())
            if capture is not None:
                capture.append(snapshot())
            if rows[-1]["game_frame"]!=prior+1:
                print("counters",counters,brawl.read_frame_counters(c.read_mem),flush=True)
                raise RuntimeError(f"nonadjacent game ticks at {i}: {prior} to {rows[-1]['game_frame']}")
        return rows

    def compare(a,b):
        return [sorted(k for k in x if x[k]!=y[k]) for x,y in zip(a,b)]

    before=observe()
    ranges=spans()
    size=sum(n for _,n in ranges)
    aligned=(size+63)&~63
    if aligned>0x1400000:
        raise ValueError("unexpected rollback size")

    def snapshot():
        data=b"".join(c.read_mem(a+j,min(n-j,0x100000))
                      for a,n in ranges for j in range(0,n,0x100000))
        return data+bytes(aligned-size)

    def reset():
        c.load_state(state)
        if before!=observe() or spans()!=ranges:
            raise RuntimeError("fixture reload failed")

    exe=Path(tmp)/"replay.exe"
    subprocess.run(["g++","-std=c++17","-O2","-Iinclude",
                    Path(__file__).with_name("replay_undo.cpp"),"-o",exe],check=True)
    def attempt():
        reset()
        clean=advance(True,depth+8)
        reset()
        control=advance(True,len(clean))
        if clean!=control:
            raise RuntimeError(f"fixture nondeterminism {compare(clean,control)}")
        reset()
        captures=[snapshot()]
        wrong=advance(False,depth,captures)
        changes=compare(clean,wrong)
        if not any(k.startswith(f"p{port}.") for fields in changes for k in fields):
            raise RuntimeError("wrong pad did not change the observed fighter state")
        if spans()!=ranges:
            raise RuntimeError("game allocations changed")
        output=subprocess.run([exe,str(aligned),str(depth)],input=b"".join(captures),
                              stdout=subprocess.PIPE,check=True,timeout=30).stdout
        metadata,restored=output.split(b"\n",1)
        undo,blocks,unique=map(int,metadata.split())
        if restored!=captures[0]:
            raise RuntimeError("journal failed byte verification")

        # The emulator stays on the wrong branch. Restore only the changed
        # pages from WordUndo. No savestate load occurs during correction.
        offset=pages=written=0
        for addr,n in ranges:
            for j in range(0,n,4096):
                i=offset+j
                end=i+min(n-j,4096)
                if captures[-1][i:end]!=restored[i:end]:
                    c.write_mem(addr+j,restored[i:end])
                    pages+=1
                    written+=end-i
            offset+=n
        if snapshot()!=restored:
            raise RuntimeError("game restore failed byte verification")
        initial=compare([before],[observe()])[0]
        replay=advance(True,len(clean))
        differences=compare(clean,replay)
        result=dict(port=port,depth=depth,action=action,frames=len(clean),mirrorBytes=aligned,
                    uniqueBlockBytes=unique*64,undoBytes=undo,changedBlocks=blocks,writes=pages,writtenBytes=written,
                    wrongTicks=sum(bool(d) for d in changes),initial=initial,
                    different=[dict(tick=i+1,fields=d) for i,d in enumerate(differences) if d],
                    matched=not initial and not any(differences))
        print(result,flush=True)
        return result

    cases=[]
    for action in ((False,True) if sweep else (attack,)):
        for depth in (range(2,max_depth+1) if sweep else (max_depth,)):
            cases.append(attempt())
    return dict(cases=cases,matched=all(case["matched"] for case in cases))
