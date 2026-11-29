#!/usr/bin/env python3
"""Check P16d variant records: parse answers and observe bindings per stage."""
import json, re, sys

ROOT = "./results/"
lines = open(sys.argv[1]).read().splitlines()
hdr = lines[0].split("\t")
for ln in lines[1:]:
    r = dict(zip(hdr, ln.split("\t")))
    if r["record"] != "valid" or not r["variant"].startswith("P16"):
        continue
    rec = json.load(open(ROOT + r["records"]))
    n = rec["run"]["parameters"].get("n")
    print("==", r["variant"], r["configuration"], r["instance"], "n=", n, "faults=", rec["harness_faults"])
    for st in rec["stages"]:
        a = st["attempts"][-1]
        for c in a["computations"]:
            es = c["execution_state"]
            err = es.get("error_verbatim")
            if err:
                err = err.strip().splitlines()[-1]
            answers = [x["verbatim"] for q in c["queries"] for x in q["answers"]]
            summ = []
            for ans in answers:
                d = dict(re.findall(r"(\w+) = (-?\d+)", ans))
                xs = {int(k[2:]): int(v) for k, v in d.items() if k.startswith("x_")}
                ys = {int(k[2:]): int(v) for k, v in d.items() if k.startswith("y_")}
                def lin(m):
                    if not m:
                        return "none"
                    b = m[min(m)] - min(m)
                    ok = all(v == i + b for i, v in m.items())
                    return f"{len(m)} vals, x_i=i+{b} ok={ok} range={min(m)}..{max(m)}"
                summ.append(f"x:{lin(xs)} y:{lin(ys)} other={ {k:v for k,v in d.items() if not k[:2] in ('x_','y_')} }")
            raw = (a.get("observe") or {}).get("raw", "")
            # bindings with integer values in observe
            bline = raw.split("\n")[0]
            xb = len(re.findall(r"'x_\d+': -?\d+", bline))
            yb = len(re.findall(r"'y_\d+': -?\d+", bline))
            heldlines = [l[:200] for l in raw.split("\n")[1:] if l and not l.startswith("main.suspended")]
            print(f"  S{st['stage']} {c['id']} states={es['states']} budget_exh={c['steps'].get('budget_exhausted')} err={err!r} susp={c['suspended'].get('at_boundary')} n_answers={len(answers)} {summ}")
            print(f"     observe: x bound={xb} y bound={yb} other={heldlines}")
            print(f"     stdout: {a.get('stdout','')[:160]!r}")
