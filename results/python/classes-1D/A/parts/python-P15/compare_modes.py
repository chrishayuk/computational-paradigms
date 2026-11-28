# For each cost/storage record, compare classification-relevant fields with the behaviour run.
import json, glob, os
root = "~/cp-roles/classifier-1D-A/"
def key(d):
    out = []
    for s in d["stages"]:
        a = s["attempts"][-1]
        for c in a["computations"]:
            out.append((s["stage"], len(s["attempts"]), c["id"], tuple(c["execution_state"]["states"]),
                        tuple(x["verbatim"] for q in c["queries"] for x in q["answers"]),
                        tuple(q["ended_by"] for q in c["queries"]),
                        (c["execution_state"]["error_verbatim"] or "").splitlines()[-1:] and (c["execution_state"]["error_verbatim"] or "").splitlines()[-1],
                        c["steps"]["stage"], c["alternatives"]["at_boundary"], c["suspended"]["at_boundary"]))
        out.append((s["stage"], "bindings", json.dumps(a["observe"]["bindings"])[:300]))
    return out
for conf in ["core", "extended", "stdlib-concurrency"]:
    recs = sorted(glob.glob(root + "results/python/%s/P15/raw/*.json" % conf))
    beh = {}
    for p in recs:
        d = json.load(open(p))
        if d["run"]["mode"] == "behaviour":
            beh[d["run"]["instance"]] = key(d)
    for p in recs:
        d = json.load(open(p)); r = d["run"]
        if r["mode"] == "behaviour": continue
        k = key(d); b = beh[r["instance"]]
        diffs = [(x, y) for x, y in zip(b, k) if x != y]
        print(conf, r["instance"], r["mode"], "DIFF" if diffs else "same", "faults:", d.get("harness_faults"))
        for x, y in diffs: print("   B:", x, "\n   M:", y)
