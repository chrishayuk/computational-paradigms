# Read-only: print every attempt of chosen stages of one record, compactly.
import json, gzip, sys
rec, stages = sys.argv[1], [int(s) for s in sys.argv[2].split(",")]
lim = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
op = gzip.open if rec.endswith(".gz") else open
d = json.load(op(rec, "rt"))
print("harness_faults", d.get("harness_faults"))
for st in d["stages"]:
    if st["stage"] not in stages:
        continue
    for a in st["attempts"]:
        print("== stage", st["stage"], "attempt", a["attempt"], "limit", a.get("limit_s"), "posed", json.dumps(a["posed"])[:300])
        print("   safety", a.get("safety_limit"), "exit", a.get("exit"), "wall", a.get("wall_time_s"))
        for c in a.get("computations", []):
            print("   comp", c["id"], json.dumps(c["execution_state"]), "steps", json.dumps(c["steps"])[:400])
            for q in c.get("queries", []):
                print("   query", q["id"], "ended_by", q.get("ended_by"), "n answers", len(q.get("answers", [])))
        print("   notes", a.get("notes"))
        print("   separate_run", json.dumps(a.get("separate_run"))[:600])
        obs = a.get("observe") or {}
        print("   observe raw:", (obs.get("raw") or "")[:lim])
        print("   stdout tail:", (a.get("stdout") or "")[-lim:])
        print("   stderr:", (a.get("stderr") or "")[:500])
