#!/usr/bin/env python3
"""The status of every hidden-variant case of wave 1b, joined to the admissibility rulings.

    tools/variant-status.py [CHECKOUT] [OUT]     (defaults: . and results/VARIANT-STATUS.tsv)

One line per line of each system's manifest (variants/wave-1b/substitutions/<system>/
manifest.tsv): the variant, configuration, instance and program; the verifier's status
(substituted, an alternative reading, or cannot substitute); the record of its run
(results/<system>/<configuration>/<problem>/raw-variants/<variant>[-alt]/, matched by
instance, program path and the record's run.constants.variant), and whether it validated;
and the ruling of variants/wave-1b/admissibility/RULINGS.tsv for (variant, sub-problem),
with its domain. Prints the counts, and every substituted line with no record or with
more than one; exits 1 if there is any.
"""
import csv, glob, gzip, json, os, sys, collections

co = sys.argv[1] if len(sys.argv) > 1 else "."
outp = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
os.chdir(co); outp = outp or "results/VARIANT-STATUS.tsv"
rul = {}
for r in csv.DictReader(open("variants/wave-1b/admissibility/RULINGS.tsv"), delimiter="\t"):
    rul[(r["variant"], r["subproblem"])] = (r["ruling"], r["domain"])

def ruling(var, sp):
    for k in ((var, sp), (var, sp[:5]), (var, sp[:4])):
        if k in rul:
            return rul[k]
    # P09d's readings: one variant serves P09d1 and P09d2
    hits = [v for (vv, s), v in rul.items() if vv == var and s.startswith(sp)]
    return hits[0] if hits else ("—", "—")

rows, bad, cnt = [], [], collections.Counter()
for system in ["absys", "swi-prolog", "python", "algol-60"]:
    base = f"variants/wave-1b/substitutions/{system}"
    recs = collections.defaultdict(list)
    fs = glob.glob(f"results/{system}/*/*/raw-variants/*/*.json") + glob.glob(f"results/{system}/*/*/raw-variants/*/*.json.gz")
    fs = [f for f in fs if not (f.endswith(".json") and f + ".gz" in fs)]   # a record over 50 MB is committed as .json.gz only
    for f in fs:
        d = json.load(gzip.open(f) if f.endswith(".gz") else open(f))
        run = d["run"]; folder = os.path.basename(os.path.dirname(f))
        recs[(run["configuration"], (run.get("constants") or {}).get("variant"), run["instance"], folder.endswith("-alt"))].append((f, run["program"]["path"]))
    for r in csv.DictReader(open(f"{base}/manifest.tsv"), delimiter="\t"):
        alt = r["status"].startswith("substituted (")
        ru, dom = ruling(r["variant"], r["subproblem"])
        recfiles = []
        if r["status"].startswith("substituted"):
            want = r["program"] if system == "algol-60" else f"{base}/{r['substituted']}"
            recfiles = [f for f, p in recs.get((r["configuration"], r["variant"], r["instance"], alt), []) if p == want]
            if len(recfiles) != 1:
                bad.append((system, r["configuration"], r["variant"], r["instance"], r["program"], r["status"], len(recfiles)))
        valid = "" if not recfiles else ("harness fault" if any(".INVALID." in f for f in recfiles) else "valid")
        cnt[(system, r["status"].split(" (")[0] + (" (alternative)" if alt else ""), valid or "no run", ru)] += 1
        rows.append([system, r["configuration"], r["variant"], r["subproblem"], r["instance"], r["program"], r["status"],
                     ru, dom, valid, ";".join(os.path.relpath(f, "results") for f in recfiles)])
with open(outp, "w") as o:
    o.write("system\tconfiguration\tvariant\tsubproblem\tinstance\tprogram\tverifier\truling\tdomain\trecord\trecords\n")
    for x in rows:
        o.write("\t".join(x) + "\n")
for k, v in sorted(cnt.items()):
    print("\t".join(k), v)
print("substituted lines without exactly one record:", len(bad))
for b in bad[:20]:
    print("  ", b)
sys.exit(1 if bad else 0)
