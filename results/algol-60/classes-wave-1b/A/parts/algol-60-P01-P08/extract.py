#!/usr/bin/env python3
"""Read-only: summarise the ALGOL 60 variant records for P01-P08 into digest.json / digest.txt in this folder."""
import json, gzip, os, sys

CLONE = "."
OUT = os.path.dirname(os.path.abspath(__file__))

rows = []
for line in open(os.path.join(OUT, "status-algol.tsv")):
    f = line.rstrip("\n").split("\t")
    if f[3][:3] not in ("P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08"):
        continue
    if f[9] not in ("valid", "harness fault"):
        continue
    rows.append(f)

digest = []
txt = []
for f in rows:
    sysname, conf, variant, sub, inst, prog, vstat, adm, within, rstat, rec = f[:11]
    path = os.path.join(CLONE, "results", rec)
    if path.endswith(".gz"):
        d = json.load(gzip.open(path, "rt"))
    else:
        d = json.load(open(path))
    entry = dict(variant=variant, configuration=conf, subproblem=sub, instance=inst, program=prog,
                 record="results/" + rec, record_status=rstat, verifier=vstat,
                 harness_faults=d.get("harness_faults"), run_notes=d.get("notes"),
                 posing=d["run"].get("posing"), complete=d["run"].get("complete"),
                 incomplete_reason=d["run"].get("incomplete_reason"), stages=[])
    txt.append("=" * 70)
    txt.append(f"{variant} {conf} {inst} {rec} [{rstat}] posing={entry['posing']} complete={entry['complete']} faults={entry['harness_faults']}")
    for st in d["stages"]:
        att = st["attempts"][-1]
        s = dict(stage=st["stage"], n_attempts=len(st["attempts"]), comps=[])
        sl = att.get("safety_limit")
        txt.append(f"  -- stage {st['stage']} attempts={len(st['attempts'])} posed={att['posed']['how']} safety={sl.get('hit') if sl else None}")
        for c in att["computations"]:
            ans = []
            for q in c["queries"]:
                for a in q["answers"]:
                    ans.append(a["verbatim"])
                txt.append(f"     query {q['id']} cap={q['cap']} ended_by={q['ended_by']}")
            es = c["execution_state"]
            s["comps"].append(dict(id=c["id"], answers=ans, states=es["states"], error=es.get("error_verbatim"),
                                   budget_exhausted=c["steps"].get("budget_exhausted"),
                                   alternatives=c["alternatives"].get("at_boundary"),
                                   suspended=c["suspended"].get("items")))
            for a in ans:
                txt.append(f"     ANSWER: {a}")
            txt.append(f"     state={es['states']} err={es.get('error_verbatim')} budget_exh={c['steps'].get('budget_exhausted')} susp={c['suspended'].get('items')}")
        s["observe"] = att["observe"]["raw"]
        s["bindings"] = att["observe"].get("bindings")
        s["stderr"] = att.get("stderr")
        s["exit"] = att.get("exit")
        s["notes"] = att.get("notes")
        txt.append("     OBSERVE: " + (att["observe"]["raw"] or "").replace("\n", " | "))
        if att.get("stderr") and "input is exhausted" not in att["stderr"]:
            txt.append("     STDERR: " + att["stderr"].replace("\n", " | ")[:500])
        entry["stages"].append(s)
    digest.append(entry)

json.dump(digest, open(os.path.join(OUT, "digest.json"), "w"), indent=1)
open(os.path.join(OUT, "digest.txt"), "w").write("\n".join(txt) + "\n")
print(len(digest), "runs")
