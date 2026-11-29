import json,os,gzip,sys,re
REPO="."
pat=sys.argv[1]
for line in open(REPO+"/results/VARIANT-STATUS.tsv"):
    c=line.rstrip("\n").split("\t")
    if c[0]!="python" or not re.match(pat,c[2]): continue
    p=REPO+"/results/"+c[10]
    d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    print("##",c[2],c[1],c[4])
    for st in d["stages"]:
        at=st["attempts"][-1]
        for comp in at["computations"]:
            ans=[a["verbatim"] for q in comp["queries"] for a in q["answers"]]
            pr=at["print"].strip().replace("\n"," | ")
            obs=[l for l in at["observe"]["raw"].splitlines() if not l.endswith("= []") and not l.endswith("= {}") and "<generator" not in l and "choice points" not in l]
            e=comp["execution_state"].get("error_verbatim")
            e=e.strip().splitlines()[-1] if e else ""
            print(f"  s{st['stage']} {at['posed']['how']} {comp['id']} {comp['execution_state']['states']} ans={ans} {'PRINT='+pr if pr!=' | '.join(ans) else ''} {e}")
            for l in obs: print("      ",l[:300])
