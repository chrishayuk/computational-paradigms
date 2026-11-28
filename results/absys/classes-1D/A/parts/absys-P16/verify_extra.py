#!/usr/bin/env python3
"""Extra checks on outcomes-raw.json and the records: held relations against the posed
ones, mode agreement, steps per stage (cost) and store (storage)."""
import json, re, glob, os, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REPO = "~/cp-roles/classifier-1D-A"
r = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "outcomes-raw.json")))
K = lambda x: (x["configuration"], x["instance"], x["stage"])
by = collections.defaultdict(dict)
for x in r:
    by[K(x)][x["mode"]] = x
F = ["semantic", "representation", "simplification", "identical_to_posed", "execution_state", "reached"]
diffs = []
for k, m in sorted(by.items()):
    b = m["behaviour"]
    for mode in ("cost", "storage"):
        o = m[mode]
        d = {f: (b[f], o[f]) for f in F if b[f] != o[f]}
        if d:
            diffs.append((k, mode, d))
print("mode differences:", diffs)
steps = {}
for k, m in sorted(by.items()):
    c = m["cost"]; s = m["storage"]
    q = s["_store"]["quantities"]
    steps[k] = {"stage": c["_steps"]["stage"], "restated": c["_steps"]["restated"],
                "printed_susp_b": m["behaviour"]["_susp"]["at_boundary"],
                "printed_susp_cost": c["_susp"]["at_boundary"],
                "store_susp_rel": q.get("susp_relations", {}).get("boundary"),
                "store_susp_rel_peak": (q.get("susp_relations", {}).get("peak") or {}).get("value"),
                "store_susp_eq": q.get("susp_equations", {}).get("boundary"),
                "bindings": q.get("bindings", {}).get("boundary"),
                "deriv_peak": (q.get("derivations", {}).get("peak") or {}).get("value"),
                "pending_peak": (q.get("pending", {}).get("peak") or {}).get("value")}
json.dump({"|".join(map(str, k)): v for k, v in steps.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "steps.json"), "w"), indent=1)
for k, v in sorted(steps.items()):
    print(k, v)
