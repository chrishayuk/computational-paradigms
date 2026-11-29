"""Check P16d variant answers: values of x and y, and the relations held (read-only)."""
import json, gzip, re
R="./results/"
for line in open("run.tsv"):
    c=line.rstrip("\n").split("\t")
    if not c[2].startswith("P16"): continue
    p=R+c[10]; d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    n=int(re.search(r"n(\d+)",c[4]).group(1))
    x1={"P16d-1":0,"P16d-2":4}[c[2]]
    print("##",c[2],c[1],c[4],c[9],"faults=%d"%len(d.get("harness_faults") or []), "stages=%d"%len(d["stages"]), "complete=",d["run"]["complete"], d["run"]["incomplete_reason"])
    for st in d["stages"]:
        at=st["attempts"][-1]; cp=at["computations"][0]
        ans=[a["verbatim"] for q in cp["queries"] for a in q["answers"]]
        o=at["observe"]["raw"]
        info=[]
        for a in ans:
            vals=dict((m.group(1)+m.group(2),int(m.group(3))) for m in re.finditer(r"\b([xy])(\d+) = (-?\d+)",a))
            rels=set((m.group(1),m.group(2)) for m in re.finditer(r"succ\((\w+), (\w+)\)",a))
            exp_x={"x%d"%i:x1+i-1 for i in range(1,n+1)}
            xv={k:v for k,v in vals.items() if k[0]=="x"}; yv={k:v for k,v in vals.items() if k[0]=="y"}
            yrels={("y%d"%i,"y%d"%(i+1)) for i in range(1,n)}; xrels={("x%d"%i,"x%d"%(i+1)) for i in range(1,n)}
            if st["stage"]==1:
                ok = (not vals) and rels==(xrels|yrels)
            else:
                ok = xv==exp_x and not yv and rels==yrels
            info.append("nvals=%d nrels=%d ok=%s head=%r"%(len(vals),len(rels),ok,a[:30]))
        first=o.splitlines()[0][:90] if o else ""
        err=at["stderr"].strip().splitlines()[-1][:100] if at["stderr"].strip() else ""
        print("  S%d natt=%d T=%s st=%s susp=%s nans=%d %s | obs1=%r | err=%r"%(st["stage"],len(st["attempts"]),at["safety_limit"]["hit"],cp["execution_state"]["states"],cp["suspended"]["at_boundary"],len(ans)," ; ".join(info),first,err))
    if d.get("harness_faults"): print("  FAULTS:",json.dumps(d["harness_faults"])[:1500])
