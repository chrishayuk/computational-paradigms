import json,sys,gzip
REPO="./results/"
p=REPO+sys.argv[1]
d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
for st in d["stages"]:
    if str(st["stage"]) not in sys.argv[2].split(","): continue
    for at in st["attempts"]:
        print("stage",st["stage"],json.dumps(at["posed"]))
        for c in at["computations"]:
            print(json.dumps(c["execution_state"],indent=1)[:3000])
            print(c["queries"])
        print("print:",at["print"]); print("stderr:",at["stderr"][-1500:]); print("notes:",at["notes"]); print("exit",at["exit"],at.get("separate_run"))
print(d["notes"], d["harness_faults"])
