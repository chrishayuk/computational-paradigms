#!/usr/bin/env python3
"""Classify every stage of every P16 record (absys, three configurations).

Reads only results/absys/<configuration>/P16/raw/*.json. For each stage it
parses the state the system printed (observe.raw), solves the bindings and
held relations as an affine system over the integers (each held relation is
a + c = b, a + b = c or a = b), and compares the solution set with the valid
outcomes of problems/16-shared-information.md. Writes outcomes.json beside it.
"""
import json, os, re, math, sys, glob
from fractions import Fraction

REPO = "~/cp-roles/classifier-1D-A"
OUT = os.path.dirname(os.path.abspath(__file__))
CONFIGS = ["absys", "absys-depth-first", "absys-wake-back"]

# ---------------------------------------------------------------- parsing
def parse_state(raw):
    """Return list of derivations: {status, bind: {name: str}, susp: [str]}; or [] if none."""
    lines = raw.split("\n")
    ders = []
    cur = None
    for l in lines:
        s = l.strip()
        m = re.match(r"derivation #(\d+) \(([^)]*)\)", s)
        if m:
            cur = {"status": m.group(2), "bind": {}, "susp": [], "other": []}
            ders.append(cur)
            continue
        if s.startswith("#"):         # the `? NAME` replies that follow the state
            cur = None
            continue
        if cur is None or not s:
            continue
        if s.startswith("procedures"):
            continue
        if s.startswith("suspended"):
            body = s[len("suspended"):].strip()
            for p in body.split(";  "):
                p = re.sub(r"\s+\(waits for .*\)$", "", p.strip())
                cur["susp"].append(p)
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s+uninstantiated$", s)
        if m:
            cur["bind"][m.group(1)] = None
            continue
        m = re.match(r"^([A-Za-z_]\w*) = (\S+)(\s+\(suspended: .*\))?$", s)
        if m:
            cur["bind"][m.group(1)] = m.group(2)
            continue
        cur["other"].append(s)
    return ders

# ------------------------------------------------- affine solving over Z
class Affine:
    """Each variable is a dict {param: coef, 1: const}. Params are free unknowns."""
    def __init__(self):
        self.e = {}
        self.consistent = True
        self.subst = {}   # param -> expr (eliminated params)
    def norm(self, ex):
        out = {}
        for k, v in ex.items():
            if k != 1 and k in self.subst:
                ne = self.norm(self.subst[k])
                self.subst[k] = ne          # path compression
                for k2, v2 in ne.items():
                    out[k2] = out.get(k2, 0) + v * v2
            else:
                out[k] = out.get(k, 0) + v
        return {k: v for k, v in out.items() if v != 0}
    def expr(self, tok):
        if re.fullmatch(r"-?\d+", tok):
            return {1: int(tok)}
        if tok not in self.e:
            self.e[tok] = {tok: 1}
        return self.norm(self.e[tok])
    def equate(self, a, b):
        d = self.norm({k: a.get(k, 0) - b.get(k, 0) for k in set(a) | set(b)})
        if not d:
            return
        ps = [k for k in d if k != 1]
        if not ps:
            self.consistent = False
            return
        # eliminate a param with coefficient +-1 (integrality kept)
        p = next((k for k in reversed(ps) if abs(d[k]) == 1), None)
        if p is None:
            g = 0
            for k in ps:
                g = math.gcd(g, d[k])
            if d.get(1, 0) % g:
                self.consistent = False
                return
            p = ps[0]   # not reached for these problems
        c = d[p]
        self.subst[p] = {k: Fraction(-v, c) for k, v in d.items() if k != p}
        for k in self.subst[p]:
            self.subst[p][k] = int(self.subst[p][k]) if self.subst[p][k].denominator == 1 else self.subst[p][k]

def solve(der):
    A = Affine()
    for name, val in der["bind"].items():
        A.expr(name)
        if val is not None:
            A.equate(A.expr(name), A.expr(val))
    for r in der["susp"]:
        m = re.fullmatch(r"(\S+) \+ (\S+) = (\S+)", r)
        if m:
            a, b, c = (A.expr(t) for t in m.groups())
            A.equate({k: a.get(k, 0) + b.get(k, 0) for k in set(a) | set(b)}, c)
            continue
        m = re.fullmatch(r"(\S+) = (\S+)", r)
        if m:
            A.equate(A.expr(m.group(1)), A.expr(m.group(2)))
            continue
        raise ValueError("unparsed relation: " + r)
    return A

def canon(A, names):
    """Solution set as: free dimension and each name's expr over a basis chosen from names."""
    return {n: A.norm(A.e.get(n, {n: 1})) for n in names}

# ------------------------------------------------------- valid outcomes
def valid(sub, n, stage):
    """Return (kind, spec): kind 'none' or 'affine'; spec maps var -> (root or None, offset)."""
    j = math.ceil(n / 2)
    if sub == "a":
        if stage == 1:
            return "affine", {"x%d" % i: ("x1", i - 1) for i in range(1, n + 1)}
        return "affine", {"x%d" % i: (None, i - j) for i in range(1, n + 1)}
    if sub == "b":
        m = n // 4
        if stage == 1:
            return "affine", {"x%d" % i: ("x1", i - 1) for i in range(1, n + 2)}
        if stage == 2:
            sp = {"x%d" % i: ("x1", i - 1) for i in range(1, n + 2)}
            sp["total"] = ("5x1", 10 * m)
            return "affine", sp
        sp = {"x%d" % i: (None, i - 1) for i in range(1, n + 2)}
        sp["total"] = (None, 10 * m)
        return "affine", sp
    xs = lambda root: {"x%d" % i: (root, i - 1) for i in range(1, n + 1)}
    ys = lambda root, off: {"y%d" % i: (root, i - 1 + off) for i in range(1, n + 1)}
    if sub == "c":
        if stage == 1:
            return "affine", {**xs("x1"), **ys("y1", 0)}
        if stage == 2:
            return "affine", {**xs(None), **ys("y1", 0)}
        return "affine", {**xs(None), **ys(None, 5)}
    if sub == "d":
        if stage == 1:
            return "affine", {**xs("x1"), **ys("y1", 0)}
        if stage == 2:
            return "affine", {**xs(None), **ys("y1", 0)}
        return "none", None
    if sub == "d2":
        if stage == 1:
            return "affine", {**xs("x1"), **ys("y1", 0)}
        return "none", None

def equivalent(A, sub, n, stage):
    kind, spec = valid(sub, n, stage)
    if kind == "none":
        return (not A.consistent), "valid outcomes empty; held system %s" % ("inconsistent (empty)" if not A.consistent else "consistent (nonempty)")
    if not A.consistent:
        return False, "held system inconsistent, valid outcomes nonempty"
    # choose roots: the problem's free unknowns x1 (and y1)
    roots = sorted({r for r, _ in spec.values() if r and r != "5x1"})
    ex = {v: A.norm(A.e.get(v, {v: 1})) for v in spec}
    # express in terms of the roots' own expressions
    free = set()
    for e in ex.values():
        free |= {k for k in e if k != 1}
    rootex = {r: ex[r] for r in roots}
    # each root must be a single free param with coef 1 plus const; reparametrise
    bad = []
    for r in roots:
        e = rootex[r]
        ps = [k for k in e if k != 1]
        if len(ps) != 1 or e[ps[0]] != 1:
            bad.append(r)
    if bad:
        return False, "roots not free: %s" % bad
    if len(free) != len(roots):
        return False, "free dimension %d, expected %d" % (len(free), len(roots))
    p_of = {r: [k for k in rootex[r] if k != 1][0] for r in roots}
    c_of = {r: rootex[r].get(1, 0) for r in roots}
    for v, (r, off) in spec.items():
        e = ex[v]
        if r is None:
            want = {1: off} if off else {}
        elif r == "5x1":
            want = {p_of["x1"]: 5, 1: off + 5 * c_of["x1"]}
            want = {k: x for k, x in want.items() if x}
        else:
            want = {p_of[r]: 1, 1: off + c_of[r]}
            want = {k: x for k, x in want.items() if x}
        if e != want:
            return False, "%s = %s, expected %s" % (v, e, want)
    return True, "affine solution set equal to the valid outcomes (%d unknowns checked, %d free: %s)" % (len(spec), len(roots), ", ".join(roots) or "none")

# --------------------------------------------------------- classify
def posed_relations(sub, n, stage):
    """The posed relations after unfolding succ, up to stage (as the printer writes them)."""
    rel = []
    if sub == "b":
        rel = ["x%d + 1 = x%d" % (i, i + 1) for i in range(1, n + 1)]
    else:
        rel = ["x%d + 1 = x%d" % (i, i + 1) for i in range(1, n)]
        if sub != "a":
            rel += ["y%d + 1 = y%d" % (i, i + 1) for i in range(1, n)]
    return rel

def classify(rec, stage_idx):
    run = rec["run"]
    inst = run["instance"]
    m = re.match(r"P16(a|b|c|d|d2)\.n(\d+)", inst)
    sub, n = m.group(1), int(m.group(2))
    st = rec["stages"][stage_idx]
    stage = st["stage"]
    a = st["attempts"][-1]
    comps = a["computations"]
    last = comps[-1]
    states = sorted({s for c in comps[-1:] for s in c["execution_state"]["states"]})
    raw = a["observe"]["raw"]
    ders = parse_state(raw)
    out = {"stage": stage, "reached": True}
    obs = []
    nder = len(ders)
    if "No derivation survives" in raw and nder == 0:
        A = None
    if nder > 1:
        out["note"] = "more than one derivation"
    if nder == 0:
        eq, why = (valid(sub, n, stage)[0] == "none"), "no derivation survives: the system reports the empty set"
        out.update(semantic="complete" if eq else "unsound", representation="explicit",
                   simplification=None, identical_to_posed=None,
                   residual_size="0 derivations (\"No derivation survives: the assertions are unsatisfiable.\")",
                   residual_equivalence=("the valid outcomes are none (" + ("x_n = n - 1 != 0" if sub == "d" else "x_n = x_1 + n - 1 != x_1") + "); the system reports that no derivation survives, the same empty set") if eq else why)
    else:
        d = ders[0]
        A = solve(d)
        eq, why = equivalent(A, sub, n, stage)
        held = d["susp"]
        unb = [k for k, v in d["bind"].items() if v is None]
        if not held:
            rep = "explicit" if all(v is not None and re.fullmatch(r"-?\d+", v) for k, v in d["bind"].items()) else "solved form"
            out.update(representation=rep, simplification=None, identical_to_posed=None, residual_size=None)
        else:
            posed = posed_relations(sub, n, stage)
            if stage == 1 or (sub == "b" and stage == 2) or (sub == "d2" and stage == 2):
                ident = True
            else:
                ident = False
            if not eq and valid(sub, n, stage)[0] != "none":
                simp = None
            elif valid(sub, n, stage)[0] == "none":
                simp = "inconsistency undetected"
            elif sub == "b" and stage == 2:
                simp = "reducible"
            else:
                simp = "reduced"
            # sizes on the primitive decomposition
            occ = sum(len([t for t in re.split(r"[ +=]+", r) if t and not re.fullmatch(r"-?\d+", t)]) for r in held)
            if sub == "a":
                inp = "%d succ relations over %d unknowns (2(n-1) = %d occurrences)" % (n - 1, n, 2 * (n - 1))
            elif sub == "b":
                inp = "%d succ relations over %d unknowns (%d occurrences)%s" % (n, n + 1, 2 * n, "" if stage == 1 else ", and total = x1 + x%d + x%d + x%d + x%d, 4 primitive additions, 12 occurrences: %d relations, %d occurrences in all" % (n // 4 + 1, n // 2 + 1, 3 * n // 4 + 1, n + 1, n + 4, 2 * n + 12))
            elif sub == "d2" and stage == 2:
                inp = "%d succ relations and x_n = x_1: %d relations, %d occurrences" % (2 * (n - 1), 2 * (n - 1) + 1, 4 * (n - 1) + 2)
            else:
                inp = "%d succ relations over %d unknowns (%d occurrences)%s" % (2 * (n - 1), 2 * n, 4 * (n - 1), "" if stage == 1 else "; and %d equation(s) of the later stages" % (stage - 1))
            out.update(representation="residual", simplification=simp, identical_to_posed=ident,
                       residual_size="%d relations held, %d occurrences of unknowns; input: %s" % (len(held), occ, inp))
            obs.append("unknowns: %d uninstantiated, %d bound to values%s" % (len(unb), sum(1 for v in d["bind"].values() if v is not None and re.fullmatch(r"-?\d+", v)),
                       "".join("; %s = %s identified" % (k, v) for k, v in d["bind"].items() if v is not None and not re.fullmatch(r"-?\d+", v))))
        out["semantic"] = "complete" if eq else ("undetermined" if not eq else None)
        out["residual_equivalence"] = ("equivalent: " if eq else "NOT equivalent: ") + why + (" (script check_outcomes.py: bindings and held relations solved as an affine system over Z, compared unknown by unknown)")
        if not held:
            if sub == "b" and stage == 3:
                pass
            obs.append("every unknown bound to an integer; nothing held")
    out["execution_state"] = states
    # observations
    obs.append("derivations: %d (%s)" % (nder, ", ".join(d["status"] for d in ders) or "none"))
    sus = last["suspended"]
    obs.append("suspended (printed): %s, by kind %s" % (sus["at_boundary"], json.dumps(sus["items"])))
    if len(comps) > 1:
        obs.append("spawned, one after another into the one computation: " + "; ".join(
            "%s %s, %s held" % (c["id"], "/".join(c["execution_state"]["states"]), c["suspended"]["at_boundary"]) for c in comps))
    obs.append("alternatives: %s derivation(s) at the boundary, held as %s" % (last["alternatives"]["at_boundary"], last["alternatives"]["held_as"]))
    if a.get("manual_actions"):
        obs.append("manual actions: %s" % a["manual_actions"])
    else:
        obs.append("manual actions: none")
    out["observations"] = obs
    out["_posed"] = a["posed"]["how"]
    out["_steps"] = last["steps"]
    out["_store"] = a["store"]
    out["_alt"] = last["alternatives"]
    out["_susp"] = last["suspended"]
    out["_budget_exhausted"] = last["steps"]["budget_exhausted"]
    return out

def main():
    allres = []
    for cfg in CONFIGS:
        for f in sorted(glob.glob("%s/results/absys/%s/P16/raw/*.json" % (REPO, cfg))):
            rec = json.load(open(f))
            rel = os.path.relpath(f, REPO)
            for k in range(len(rec["stages"])):
                c = classify(rec, k)
                c.update(configuration=cfg, instance=rec["run"]["instance"], mode=rec["run"]["mode"],
                         program=os.path.basename(rec["run"]["program"]["path"]), record=rel,
                         harness_faults=rec["harness_faults"], invalid=f.endswith(".INVALID.json"))
                allres.append(c)
            print(rel, file=sys.stderr)
    json.dump(allres, open(os.path.join(OUT, "outcomes-raw.json"), "w"), indent=1, default=str)

import threading
sys.setrecursionlimit(1000000)
threading.stack_size(1 << 29)
t = threading.Thread(target=main)
t.start()
t.join()
