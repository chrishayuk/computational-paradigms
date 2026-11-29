# Read-only: group runs of the same (variant, instance) across configurations,
# printing each distinct per-stage behaviour once.
import json, gzip, os, sys, re
CLONE = "."
OUT = os.path.dirname(os.path.abspath(__file__))
filt = sys.argv[1] if len(sys.argv) > 1 else ""
maxraw = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
groups = {}
for line in open(os.path.join(OUT, "lines.tsv")):
    f = line.rstrip("\n").split("\t")
    if f[6] != "substituted" or not f[3].startswith(filt):
        continue
    rec = os.path.join(CLONE, "results", f[10])
    op = gzip.open if rec.endswith(".gz") else open
    d = json.load(op(rec, "rt"))
    sig = []
    for st in d["stages"]:
        a = st["attempts"][-1]
        comps = [(c["id"], tuple(c["execution_state"]["states"]), c["execution_state"].get("error_verbatim"),
                  c["steps"].get("budget_exhausted")) for c in a.get("computations", [])]
        raw = (a.get("observe") or {}).get("raw") or ""
        sig.append((st["stage"], len(st["attempts"]), a["posed"]["how"], tuple(comps), raw,
                    bool(a.get("safety_limit", {}).get("hit"))))
    key = (f[2], f[4], f[5])
    groups.setdefault(key, []).append((f[1], tuple(sig), d.get("harness_faults"), f[10]))
for key, runs in groups.items():
    print("=" * 70)
    print(key)
    seen = {}
    for cfg, sig, hf, rec in runs:
        seen.setdefault(sig, []).append(cfg)
        if hf:
            print("HARNESS_FAULTS", cfg, json.dumps(hf)[:800])
    for sig, cfgs in seen.items():
        print("  configs:", cfgs)
        for (stage, natt, how, comps, raw, sl) in sig:
            print("  -- stage", stage, "attempts", natt, how, comps, "SAFETY" if sl else "")
            r = raw if len(raw) <= maxraw else raw[:maxraw] + "...[%d chars]" % len(raw)
            print("     " + r.replace("\n", "\n     "))
