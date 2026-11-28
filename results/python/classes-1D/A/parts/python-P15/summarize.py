# Summarize the P15 raw records: per stage, attempt and computation.
import json, glob, gzip, sys, os
root = "~/cp-roles/classifier-1D-A/"
def load(p):
    return json.load(gzip.open(p) if p.endswith(".gz") else open(p))
def cut(s, n=400):
    s = "" if s is None else str(s)
    return s if len(s) <= n else s[:n] + " ...[%d chars]" % len(s)
for p in sorted(glob.glob(root + "results/python/*/P15/raw*/*.json*")):
    d = load(p); r = d["run"]
    print("=" * 100)
    print(p[len(root):], "| mode", r["mode"], "| posing", r["posing"], "| complete", r["complete"], r["incomplete_reason"])
    if d.get("harness_faults"): print(" HARNESS_FAULTS:", d["harness_faults"])
    if d.get("notes"): print(" notes:", cut(d["notes"], 600))
    for s in d["stages"]:
        for a in s["attempts"]:
            print(" stage", s["stage"], "attempt", a["attempt"], "posed", a["posed"]["how"], a["posed"]["reason"], "replayed", a["posed"]["replayed"], "cab", a["posed"]["continued_after_budget"])
            for c in a["computations"]:
                st = c["execution_state"]
                print("  comp", c["id"], "states", st["states"], "determined", st["determined"])
                print("   basis:", cut(st["basis"], 300))
                if st["error_verbatim"]: print("   ERROR:", cut(st["error_verbatim"], 600))
                for q in c["queries"]:
                    print("   query", q["id"], "cap", q["cap"], "ended_by", q["ended_by"], "answers", [x["verbatim"] for x in q["answers"]], [x.get("steps_at") for x in q["answers"]])
                stp = c["steps"]
                print("   steps stage", stp["stage"], "restated", stp["restated"], "to_first", stp["to_first_answer"], "to_end", stp["to_end"], "budget_exh", stp["budget_exhausted"])
                print("   alternatives", c["alternatives"]["at_boundary"], c["alternatives"]["by_type"], "pd", c["alternatives"]["problem_defined"], "| suspended", c["suspended"]["at_boundary"], c["suspended"]["items"])
                if c.get("problem_operations"): print("   problem_operations", c["problem_operations"])
            print("  observe.raw:", cut(a["observe"]["raw"], 700))
            print("  bindings:", cut(a["observe"]["bindings"], 300))
            print("  print:", cut(a["print"], 300))
            if a["stderr"]: print("  stderr:", cut(a["stderr"], 500))
            q = a["store"]["quantities"]
            if q: print("  store:", cut(q, 400))
            print("  exit", a["exit"], "safety", a["safety_limit"], "wall", a["wall_time_s"])
            if a.get("notes"): print("  notes:", cut(a["notes"], 500))
