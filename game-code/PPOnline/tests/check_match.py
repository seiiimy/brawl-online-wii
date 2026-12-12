"""Compare in-game evidence without distributing profiles or game data."""
from pathlib import Path
import re

def trace(folder):
    log=(folder/"network.log").read_text(encoding="utf8")
    if any(t in log for t in ("Unhandled Exception","Invalid read","Invalid write",
                              "play session lost","play timeout","submit failed","mismatch")):
        raise ValueError("runtime fault in "+str(folder))
    pads={int(n):(int(f),h) for n,f,h in re.findall(r"play=(\d+) game=(\d+) hash=([a-f0-9A-F]+)",log)}
    fighters={(int(f),int(p)):(int(s),d) for p,s,f,d in re.findall(
        r"fighter port=(\d+) stocks=(\d+) gameframe=(\d+) damage=([a-f0-9A-F]+)",log)}
    ends=re.findall(r"game set frame=(\d+)",log)
    if len(ends)!=1 or "screen=2 " not in log.split("game set frame=")[-1]:
        raise ValueError("expected Game Set and return to character select")
    states={int(f):s for f,s in re.findall(r"state frame=(\d+) (rng=[^\r\n]+)",log)}
    poses={(int(f),int(p)):s for f,p,s in re.findall(r"pose frame=(\d+) port=(\d+) (x=[^\r\n]+)",log)}
    return pads,fighters,int(ends[0]),states,poses

def compare(folder):
    x,y=(trace(folder/str(i)) for i in (0,1))
    if x[2]!=y[2] or x[2]<240:
        raise ValueError(f"Game Set frames differ or too early {x[2]} {y[2]}")
    print("Game Set at",x[2],"on both peers")
    for label,index in (("pad hashes",0),("fighter samples",1),("RNG and serial",3),("positions and actions",4)):
        a,b=x[index],y[index]
        if not a or not b:
            raise ValueError("no "+label)
        limit=max(max(a),max(b))
        keys=sorted(k for k in a.keys() | b.keys() if k<=limit)
        for k in keys:
            if a.get(k)!=b.get(k):
                raise ValueError(f"{label} differ at {k}: {a.get(k)} != {b.get(k)}")
        print(label,len(keys),"matching through",limit)
    if any(k not in x[0] or k not in y[0] for k in range(120,601,120)):
        raise ValueError("incomplete input run")
    if any((f,p) not in x[1] or (f,p) not in y[1] for f in (240,360,480,600) for p in (0,1)):
        raise ValueError("incomplete fighter sample set")

if __name__=="__main__":
    import sys
    compare(Path(sys.argv[1]))
