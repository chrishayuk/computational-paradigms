"""Head and tail of answers and observe for P16 variant runs (read-only)."""
import json, gzip, sys
R="./results/"
for line in open("run.tsv"):
    c=line.rstrip("\n").split("\t")
    if not c[2].startswith("P16"): continue
    if len(sys.argv)>1 and sys.argv[1] not in (c[1]+" "+c[4]): continue
    p=R+c[10]; d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    print("##",c[2],c[1],c[4],c[9],"faults=",json.dumps(d.get("harness_faults"))[:600])
    for st in d["stages"]:
        at=st["attempts"][-1]
        for cp in at["computations"]:
            ans=[a["verbatim"] for q in cp["queries"] for a in q["answers"]]
            print(" S%d natt=%d T=%s states=%s nans=%d susp=%s"%(st["stage"],len(st["attempts"]),at["safety_limit"]["hit"],cp["execution_state"]["states"],len(ans),cp["suspended"]["at_boundary"]))
            for a in ans:
                print("   ANS head:",repr(a[:200])); print("   ANS tail:",repr(a[-250:]))
        o=at["observe"]["raw"]
        print("   OBS head:",repr(o[:300])); print("   OBS tail:",repr(o[-400:]))
        if at["stderr"]: print("   ERR:",repr(at["stderr"][-200:]))
