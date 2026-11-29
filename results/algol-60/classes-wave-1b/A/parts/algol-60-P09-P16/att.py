"""Print attempt-level timing, safety and notes for records (read-only)."""
import json, sys, gzip
R="./results/"
for rel in sys.argv[1:]:
    p=R+rel
    d=json.load(gzip.open(p,"rt")) if p.endswith(".gz") else json.load(open(p))
    print("==",rel, "notes:", json.dumps(d.get("notes"))[:1500])
    for st in d["stages"]:
        for at in st["attempts"]:
            print(" S",st["stage"],"A",at["attempt"],at["limit_s"],"wall",at["wall_time_s"],json.dumps(at["safety_limit"]),json.dumps(at["exit"]), json.dumps(at.get("notes"))[:600] if at.get("notes") else "")
