"""Summarise the python P01-P08 variant records named by VARIANT-STATUS.tsv.

Reads only: results/VARIANT-STATUS.tsv (python lines) and the named records.
Writes only: summary.txt in this folder.
"""
import gzip, json, os, sys

REPO = "."
OUT = os.path.dirname(os.path.abspath(__file__))


def load(path):
    if path.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    with open(path) as f:
        return json.load(f)


def short(s, n=700):
    s = s or ""
    return s if len(s) <= n else s[:n] + f"...[{len(s)} chars]"


lines = []
with open(os.path.join(REPO, "results/VARIANT-STATUS.tsv")) as f:
    header = f.readline().rstrip("\n").split("\t")
    for line in f:
        cols = line.rstrip("\n").split("\t")
        if cols[0] != "python":
            continue
        row = dict(zip(header, cols))
        if row["variant"][:3] in {f"P0{i}" for i in range(1, 9)}:
            lines.append(row)

out = []
for row in lines:
    rec_path = os.path.join(REPO, "results", row["records"])
    out.append("=" * 100)
    out.append(f"{row['variant']} {row['configuration']} {row['instance']} verifier={row['verifier']} record={row['record']}")
    out.append(f"  {row['records']}")
    try:
        d = load(rec_path)
    except Exception as e:
        out.append(f"  LOAD ERROR {e}")
        continue
    out.append(f"  complete={d['run'].get('complete')} incomplete_reason={d['run'].get('incomplete_reason')} faults={d.get('harness_faults')} notes={d.get('notes')}")
    for st in d["stages"]:
        for at in st["attempts"]:
            out.append(f"  -- stage {st['stage']} attempt {at['attempt']} posed={at['posed'].get('how')}/{at['posed'].get('reason')}")
            for c in at["computations"]:
                es = c["execution_state"]
                out.append(f"     comp {c['id']} states={es['states']} err={short(es.get('error_verbatim'), 300)} budget_exh={c['steps'].get('budget_exhausted')} steps={c['steps'].get('stage')}")
                out.append(f"       basis: {short(es.get('basis'), 300)}")
                for q in c["queries"]:
                    ans = [a["verbatim"] for a in q["answers"]]
                    out.append(f"       query {q['id']} ended_by={q['ended_by']} n={len(ans)} answers={short(repr(ans), 900)}")
                out.append(f"       alts={c['alternatives'].get('at_boundary')} {c['alternatives'].get('by_type')} susp={c['suspended'].get('items')}")
            out.append("     observe: " + short(at["observe"].get("raw"), 1200).replace("\n", "\n              "))
            out.append("     print: " + short(at.get("print"), 900).replace("\n", " | "))
            if at.get("stdout") != at.get("print"):
                out.append("     stdout: " + short(at.get("stdout"), 600))
            if at.get("stderr"):
                out.append("     stderr: " + short(at.get("stderr"), 600))
            out.append(f"     safety={at['safety_limit']} exit={at['exit']} notes={at.get('notes')}")

with open(os.path.join(OUT, "summary.txt"), "w") as f:
    f.write("\n".join(out) + "\n")
print(len(lines), "lines")
