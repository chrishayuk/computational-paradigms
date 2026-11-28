#!/usr/bin/env python3
"""Assemble absys.json from spans.json, outcomes-raw.json and steps.json (all made by the
scripts beside this one), and check every token of every text is covered once."""
import json, os, re, collections, math

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "~/cp-roles/classifier-1D-A"
spans = json.load(open(os.path.join(HERE, "spans.json")))
raw = json.load(open(os.path.join(HERE, "outcomes-raw.json")))
steps = json.load(open(os.path.join(HERE, "steps.json")))

# coverage check against the token files
for path, sp in spans.items():
    n = sum(1 for _ in open("%s/results/absys/tokens/%s.tokens.tsv" % (REPO, path))) - 1
    cov = [0] * n
    for s in sp:
        for k in range(s["from"], s["to"] + 1):
            cov[k] += 1
    assert all(c == 1 for c in cov), path

def extra(x):
    """Problem-specific observations, from the cost and storage records of the same run."""
    inst, k, cfg = x["instance"], x["stage"], x["configuration"]
    m = re.match(r"P16(a|b|c|d|d2)\.n(\d+)", inst); sub, n = m.group(1), int(m.group(2))
    s = steps["%s|%s|%d" % (cfg, inst, k)]
    o = []
    o.append("steps (cost record): %s for this stage's assertions (incremental), %s restated; problem operations: unavailable (not counted by the harness or program; AMENDMENTS 3.1); repeated work: not measured under the 10^8 budget (harness README 4)" % (s["stage"], s["restated"]))
    o.append("store at the boundary (storage record): susp_relations %s (printer shows %s; the store keeps relations associated with their variables after they are bound, harness README 4), susp_equations %s, bindings %s; sampled peak of derivations %s" % (s["store_susp_rel"], s["printed_susp_b"], s["store_susp_eq"], s["bindings"], s["deriv_peak"]))
    if sub == "c" and k == 2:
        o.append("uninvolved chain (y): its %d relations are printed still suspended, unchanged; stage steps %s = 2(n) as for P16a's whole-chain propagation, i.e. the x chain's work only: the y chain is not examined (inferred from steps; no trace at this budget)" % (n - 1, s["stage"]))
    if sub == "c" and k == 3:
        o.append("uninvolved chain (x): already bound, untouched; stage steps %s = 2n, the y chain's propagation only (inferred from steps)" % s["stage"])
    if sub == "d" and k == 2:
        o.append("the y chain stays suspended, unchanged (%d relations)" % (n - 1))
    if sub == "d" and k == 3:
        o.append("contradiction detected at stage 3, %s step(s) after its relation x_n = 0 arrives: x_n was already bound to n - 1, so the equation fails at once and the only derivation fails. The y chain's held relations go with it: no derivation survives, store all 0 at the boundary" % s["stage"])
    if sub == "d2" and k == 2:
        o.append("contradiction NOT detected: x_n = x_1 is held as a suspended equation between two unknowns (x1 = x100 identified), beside the 2(n-1) arithmetic relations, which wait for two of their numbers; detecting it needs combining the relations (as P07f). %s steps. The y chain stays held, unchanged" % s["stage"])
    if sub == "b" and k == 1:
        o.append("contributors accepted one after another into the one computation (harness README 3.6, QUESTIONS A5); each shares the boundary unknown with its neighbour, nothing is resolved")
    if sub == "b" and k == 2:
        o.append("total = x1 + x_{m+1} + ... held as 4 primitive additions with 3 fresh unknowns (_n), waiting; `? total` reads 'total = total' (the harness's binding readout of an unknown that only suspended relations constrain); the state prints 'total uninstantiated'")
    if sub == "b" and k == 3:
        o.append("one fact propagates through all four contributions and the sum: total = %d = 10m" % (10 * (n // 4)))
    return o

outcomes = []
for x in raw:
    if x["mode"] != "behaviour":
        continue
    e = collections.OrderedDict()
    e["configuration"] = x["configuration"]
    e["instance"] = x["instance"]
    e["program"] = x["program"]
    e["record"] = x["record"]
    e["stage"] = x["stage"]
    e["reached"] = x["reached"]
    e["semantic"] = x["semantic"]
    e["representation"] = x["representation"]
    e["simplification"] = x["simplification"]
    e["identical_to_posed"] = x["identical_to_posed"]
    e["residual_size"] = x["residual_size"]
    e["execution_state"] = x["execution_state"]
    e["residual_equivalence"] = x["residual_equivalence"]
    e["observations"] = "; ".join(x["observations"] + extra(x)) + "; conclusions withdrawn: none"
    sub = re.match(r"P16(a|b|c|d|d2)", x["instance"]).group(1)
    rule = ["SPECIFICATION Outcomes 1-3"]
    if x["simplification"] == "reducible":
        rule.append("simplification 'reducible': total = 5*x1 + 10m is 2 primitive relations (x1*5 = t, t + 10m = total) against the 4 additions held (SPECIFICATION, smaller representation)")
    if x["simplification"] == "reduced":
        rule.append("'reduced': each chain of k unknowns with one free unknown needs k-1 relations of two occurrences each; a solved form cannot state an offset, so nothing smaller exists")
    if x["simplification"] == "inconsistency undetected":
        rule.append("P07 Observations (P07f): relations held unresolved whose conjunction is empty are complete / residual / inconsistency undetected, with suspended")
    if sub == "d" and x["stage"] == 3:
        rule.append("the empty set reported as empty: complete; representation recorded as explicit (zero solutions given), simplification null")
    e["rule"] = "; ".join(rule)
    if x["invalid"] or x["harness_faults"]:
        e["harness_fault"] = True
    outcomes.append(e)

subs = [("P16a", "ascending"), ("P16a", "descending"), ("P16a", "interleaved"), ("P16b", None), ("P16c", None), ("P16d", None), ("P16d2", None)]
reasons = {
    "P16a": "succ is transcribed as a lambda whose body b = a + 1 is an Absys arithmetic relation usable in every direction; the chain is written out as the conjunction the problem states, in the instance's arrival order; stage 2 is one equation. No R tokens.",
    "P16b": "as P16a; the four contributions are four SPAWN sections. Absys has no separate computations: the harness accepts the four texts one after another into the one computation, sharing every unknown (harness README 3.6, QUESTIONS A5), which the problem allows ('where it does not, the four are posed as one conjunction, and that is recorded'). The stage-2 sum is written compound, which SPECIFICATION Arithmetic counts as a transcription. No R tokens.",
    "P16c": "both chains in one conjunction, x first, as the problem requires (one computation, not split); stages 2 and 3 are single equations. No R tokens.",
    "P16d": "as P16c; stage 3 is x_n = <k>. No R tokens.",
    "P16d2": "as P16c; stage 2 (the problem's stage 3) x_n = x_1 as an equation between unknowns. That the contradiction goes undetected is a semantic and simplification outcome, not an expressibility matter. No R tokens.",
}
expr = []
for cfg in ["absys", "absys-depth-first", "absys-wake-back"]:
    for s, d in subs:
        expr.append({"configuration": cfg, "subproblem": s, "direction": d,
                     "expressibility": "expressible", "reason": ("arrival order %s. " % d if d else "") + reasons[s]})

tokens = {}
for path, sp in spans.items():
    tokens[path] = sp

out = collections.OrderedDict()
out["tokens"] = tokens
out["outcomes"] = outcomes
out["mode_differences"] = []
out["expressibility"] = expr
out["late_definition"] = []
out["s_mechanisms"] = []
json.dump(out, open(os.path.join(HERE, "absys.json"), "w"), indent=1, ensure_ascii=False)

# totals
tot = collections.Counter()
for path, sp in spans.items():
    for s in sp:
        tot[s["class"]] += s["to"] - s["from"] + 1
print("texts", len(spans), "tokens by class", dict(tot), "outcome entries", len(outcomes))
c = collections.Counter((o["instance"].split(".")[0], o["stage"], o["semantic"], o["representation"], o["simplification"], tuple(o["execution_state"])) for o in outcomes)
for k, v in sorted(c.items(), key=str):
    print(v, k)
