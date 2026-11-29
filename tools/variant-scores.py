#!/usr/bin/env python3
"""Score the hidden-variant runs of wave 1b against each program's primary classification.

    tools/variant-scores.py [OUT]        (default: results/VARIANT-SCORES.tsv)

PROTOCOL.md, "Writing a program", rule 6: a program fails a variant where the
classification of its run on the variant (against that variant's valid outcomes)
differs from its classification on the original constants, on the semantic and
effects axes. Each classifier is compared with itself: A's variant classes
(results/<system>/classes-wave-1b/A/) with A's primary classes (classes, classes-1B,
classes-1C, classes-1D), and B's with B's.

A case is one run: (system, configuration, variant, instance, program, reading where
an alternative reading was run). For each stage, the set of semantic classes (over
the stage's readings and computations) and, for P11, the effects class are compared.
A case is:
  stable, correct       every stage the same as the primary, and every stage complete
  stable, not correct   every stage the same, some stage not complete
  deteriorated          a stage complete on the original (in any of its readings or
                        computations) is not complete on the variant in any
  improved              a stage not complete on the original is complete on the variant,
                        and none deteriorated
  changed               otherwise different (between classes other than complete)
  no primary            the classifier has no primary class for that program and instance
Pass, by the protocol's rule: stable (either kind). Each case carries its ruling from
results/VARIANT-STATUS.tsv (admissible, ambiguous, structural), so the primary score is
read from admissible cases only.
"""
import collections, csv, json, os, sys

outp = sys.argv[1] if len(sys.argv) > 1 else "results/VARIANT-SCORES.tsv"
SYSTEMS = ["absys", "swi-prolog", "python", "algol-60"]
PRIMARY = ["classes", "classes-1B", "classes-1C", "classes-1D"]

def norm_prog(system, cfg, p):
    p = p or ""
    for pre in (f"programs/{system}/{cfg}/", f"{cfg}/"):
        if p.startswith(pre):
            p = p[len(pre):]
    return p

def sem_of(e):
    if e.get("reached") is False:
        return ["not reached"]
    v = e.get("semantic")
    if isinstance(v, dict):
        return [str(x).split("(")[0].strip().lower() for x in v.values()]
    if isinstance(v, list):
        return [str(x).split("(")[0].strip().lower() for x in v]
    if v is None:
        return ["not reached"] if e.get("reached") is False else ["none"]
    s = str(v)
    if ";" in s:      # "complete (rational reading); unsound (finite reading)", "P09d1: x; P09d2: y"
        return [x.split(":")[-1].split("(")[0].strip().lower() for x in s.split(";")]
    return [s.split(":")[-1].split("(")[0].strip().lower()]

def eff_of(e):
    v = e.get("effects")
    if isinstance(v, dict):
        for k in ("class_at_problem_end", "final_classification", "class", "classification"):
            if k in v:
                return str(v[k]).lower()
        return None
    if isinstance(v, str):
        return (e.get("effects_at_problem_end") or v).lower()
    return None

# a classifier may name a case by the substituted copy's path: map it to the committed program
subst = {}
for system in SYSTEMS:
    for r in csv.DictReader(open(f"variants/wave-1b/substitutions/{system}/manifest.tsv"), delimiter="\t"):
        if r["substituted"]:
            subst[(system, f"variants/wave-1b/substitutions/{system}/{r['substituted']}")] = r["program"]

status = {}
for r in csv.DictReader(open("results/VARIANT-STATUS.tsv"), delimiter="\t"):
    if r["record"]:
        alt = "-alt/" in r["records"]
        status[(r["system"], r["configuration"], r["variant"], r["instance"], norm_prog(r["system"], r["configuration"], r["program"]), alt)] = r

rows = []
for role in "AB":
    for system in SYSTEMS:
        prim = collections.defaultdict(lambda: collections.defaultdict(set)); peff = {}
        for c in PRIMARY:
            f = f"results/{system}/{c}/{role}/{system}.json"
            if not os.path.exists(f):
                continue
            for e in json.load(open(f))["outcomes"]:
                if e.get("final_attempt") is False:
                    continue
                k = (e["configuration"], e["instance"], norm_prog(system, e["configuration"], e["program"]))
                prim[k][e["stage"]].update(sem_of(e))
                if eff_of(e):
                    peff[k] = eff_of(e)
        var = collections.defaultdict(lambda: collections.defaultdict(set)); veff = {}
        for e in json.load(open(f"results/{system}/classes-wave-1b/{role}/{system}.json"))["outcomes"]:
            alt = "-alt/" in str(e.get("record", "")) or "alternative" in json.dumps(e).lower() and system == "algol-60" and "C3" in str(e.get("record", "")) + str(e.get("program", ""))
            prog0 = subst.get((system, e["program"]), e["program"])
            k = (e["configuration"], e["variant"], e["instance"], norm_prog(system, e["configuration"], prog0), alt)
            var[k][e["stage"]].update(sem_of(e))
            if eff_of(e):
                veff[k] = eff_of(e)
        for k, stages in var.items():
            cfg, v, inst, prog, alt = k
            st = status.get((system, cfg, v, inst, prog, alt)) or status.get((system, cfg, v, inst, prog, not alt)) or {}
            p = prim.get((cfg, inst, prog))
            if not p:
                result, detail = "no primary", ""
            else:
                det = imp = chg = 0; same = True; allc = True
                for sg, vs in stages.items():
                    ps = p.get(sg, set())
                    if vs != ps:
                        same = False
                        # over a stage's readings and computations: complete lost is a deterioration,
                        # complete gained an improvement; any other move a change
                        if "complete" in ps and "complete" not in vs:
                            det += 1
                        elif "complete" in vs and "complete" not in ps:
                            imp += 1
                        else:
                            chg += 1
                    if vs != {"complete"}:
                        allc = False
                pe, ve = peff.get((cfg, inst, prog)), veff.get(k)
                if pe and ve and pe != ve:
                    same = False
                    if pe == "exact": det += 1
                    elif ve == "exact": imp += 1
                    else: chg += 1
                if same:
                    result = "stable, correct" if allc else "stable, not correct"
                elif det:
                    result = "deteriorated"
                elif imp and not chg:
                    result = "improved"
                else:
                    result = "changed"
                detail = "; ".join(f"stage {sg}: {'/'.join(sorted(p.get(sg, set()))) or '-'} -> {'/'.join(sorted(vs))}"
                                   for sg, vs in sorted(stages.items()) if vs != p.get(sg, set()))
                if pe and ve and pe != ve:
                    detail += f"; effects: {pe} -> {ve}"
            rows.append([role, system, cfg, v, inst, prog, "alternative reading" if alt else "", st.get("ruling", "—"),
                         st.get("domain", "—"), st.get("record", "—"), result, detail])

with open(outp, "w") as o:
    o.write("classifier\tsystem\tconfiguration\tvariant\tinstance\tprogram\treading\truling\tdomain\trecord\tresult\tchange\n")
    for r in rows:
        o.write("\t".join(r) + "\n")
c = collections.Counter((r[0], r[1], r[7], r[10]) for r in rows)
for k, v in sorted(c.items()):
    print("\t".join(k), v)
