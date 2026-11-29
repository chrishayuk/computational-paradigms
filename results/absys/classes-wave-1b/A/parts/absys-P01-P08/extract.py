# Read-only: summarise each variant run record named in lines.tsv.
import json, gzip, os, sys
CLONE = "."
OUT = os.path.dirname(os.path.abspath(__file__))
filt = sys.argv[1] if len(sys.argv) > 1 else ""
for line in open(os.path.join(OUT, "lines.tsv")):
    f = line.rstrip("\n").split("\t")
    if f[6] != "substituted" or not f[3].startswith(filt):
        continue
    rec = os.path.join(CLONE, "results", f[10])
    op = gzip.open if rec.endswith(".gz") else open
    d = json.load(op(rec, "rt"))
    print("=" * 70)
    print(f[2], f[1], f[4], f[10])
    print("posing", d["run"].get("posing"), "complete", d["run"].get("complete"), d["run"].get("incomplete_reason"))
    if d.get("harness_faults"):
        print("HARNESS_FAULTS", json.dumps(d["harness_faults"])[:1500])
    for st in d["stages"]:
        a = st["attempts"][-1]
        print("-- stage", st["stage"], "attempts", len(st["attempts"]), "posed", a["posed"]["how"], a["posed"]["reason"])
        for c in a.get("computations", []):
            es = c["execution_state"]
            print("   comp", c["id"], "states", es["states"], "err", es.get("error_verbatim"),
                  "budget_exh", c["steps"].get("budget_exhausted"), "alts", c["alternatives"].get("at_boundary"),
                  "susp", c["suspended"].get("at_boundary"))
        raw = (a.get("observe") or {}).get("raw") or ""
        print("   raw:", raw.replace("\n", "\n        ")[:3000])
        if a.get("safety_limit", {}).get("hit"):
            print("   SAFETY", a["safety_limit"])
        if a.get("notes"):
            print("   notes", a["notes"])
        if a.get("stderr"):
            print("   stderr", a["stderr"][:500])
    if d.get("notes"):
        print("notes", d["notes"][2:])
