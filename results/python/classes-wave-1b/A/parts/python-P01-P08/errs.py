import json,os,gzip
REPO="."
for line in open(REPO+"/results/VARIANT-STATUS.tsv"):
    c=line.rstrip("\n").split("\t")
    if c[0]!="python" or not c[2][:3] in {f"P0{i}" for i in range(1,9)}: continue
    p=REPO+"/results/"+c[10]
    d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    for st in d["stages"]:
        for at in st["attempts"]:
            for comp in at["computations"]:
                e=comp["execution_state"].get("error_verbatim")
                if e: print(c[2],c[1],c[4],st["stage"],at["attempt"],repr(e.strip().splitlines()[-1]))
            if len(st["attempts"])>1 or at["safety_limit"]["hit"]: print("MULTI/SAFETY",c[2],c[1],c[4],st["stage"])
    if d.get("harness_faults"): print("FAULT",c[2],c[1],d["harness_faults"])
