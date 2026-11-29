#!/usr/bin/env python3
"""Summarise the python wave-1b variant records for P09-P16 (read-only).

Usage: extract.py STATUS_LINES.tsv [PROBLEM-FILTER-REGEX]
Reads the given python lines of VARIANT-STATUS.tsv, and prints, for every
valid record, per stage (last attempt) per computation: states, budget,
error last line, answers; plus observe raw, print, effects, harness faults.
"""
import gzip, json, re, sys

ROOT = "./results/"


def load(path):
    p = ROOT + path
    if p.endswith(".gz"):
        with gzip.open(p, "rt") as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


def short(s, n=400):
    s = "" if s is None else str(s)
    return s if len(s) <= n else s[:n] + f"...[{len(s)} chars]"


def summarise(rec, full=False):
    out = []
    out.append(f"  harness_faults={rec.get('harness_faults')} rec_effects={short(rec.get('effects'))}")
    for st in rec["stages"]:
        atts = st["attempts"]
        a = atts[-1]
        out.append(f"  STAGE {st['stage']} attempts={len(atts)} posed={a['posed']['how']}/{a['posed']['reason']} safety={a['safety_limit']['hit']}")
        for c in a.get("computations", []):
            es = c["execution_state"]
            err = es.get("error_verbatim")
            if err:
                err = err.strip().splitlines()[-1]
            ans = []
            for q in c.get("queries", []):
                vs = [x["verbatim"] for x in q["answers"]]
                ans.append(f"{q['id']}:{q['ended_by']}:{vs if full else short(vs, 300)}")
            out.append(f"    comp {c['id']} states={es['states']} budget_exh={c['steps'].get('budget_exhausted')} err={err!r} alt={c['alternatives'].get('at_boundary')} susp={c['suspended'].get('at_boundary')} {c['suspended'].get('items') or ''}")
            for x in ans:
                out.append(f"      answers {x}")
        ob = a.get("observe") or {}
        out.append(f"    observe: {short(ob.get('raw'), 2000 if full else 600)!r}")
        if a.get("print") != a.get("stdout"):
            out.append(f"    print: {short(a.get('print'))!r}")
        out.append(f"    stdout: {short(a.get('stdout'), 600)!r}")
        if a.get("effects"):
            out.append(f"    effects: {a['effects']}")
        if a.get("manual_actions"):
            out.append(f"    manual: {a['manual_actions']}")
    return "\n".join(out)


def main():
    lines = open(sys.argv[1]).read().splitlines()
    filt = re.compile(sys.argv[2]) if len(sys.argv) > 2 else None
    full = len(sys.argv) > 3
    hdr = lines[0].split("\t")
    for ln in lines[1:]:
        r = dict(zip(hdr, ln.split("\t")))
        if r.get("record") not in ("valid", "harness fault"):
            continue
        if filt and not filt.search(r["variant"] + " " + r["instance"]):
            continue
        for path in r["records"].split(","):
            path = path.strip()
            print(f"== {r['variant']} {r['configuration']} {r['instance']} {path}")
            print(summarise(load(path), full))


if __name__ == "__main__":
    main()
