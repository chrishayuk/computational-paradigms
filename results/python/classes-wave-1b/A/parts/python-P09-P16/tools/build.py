#!/usr/bin/env python3
"""Build python.json: classify every valid python wave-1b run of P09-P16
against its variant's valid outcomes (set/p09.md ... p16.md).

The valid outcomes are restated below by hand from the set's files; every
reported answer is parsed and compared with them, and any record that does
not fit the expected shape raises, so that no stage is classed by default.
"""
import gzip, json, re, sys
from itertools import combinations

ROOT = "./results/"
OUT = "results/python/classes-wave-1b/A/parts/python-P09-P16/python.json"
STATUS = "results/python/classes-wave-1b/A/parts/python-P09-P16/tools/status-python.tsv"
SUBST = "variants/wave-1b/substitutions/python/"


# ---------- parsing ----------------------------------------------------------

def split_top(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "⟨":
            depth += 1
        elif ch == "⟩":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def val(v):
    v = v.strip()
    if v.startswith("⟨"):
        inner = v[1:-1]
        return tuple(val(x) for x in inner.split(",")) if inner else ()
    if v.startswith("'"):
        return v[1:]
    return int(v)


def parse(ans):
    d = {}
    for part in split_top(ans):
        k, v = part.split(" = ", 1)
        d[k.strip()] = val(v)
    return d


# ---------- record access ----------------------------------------------------

def load(path):
    p = ROOT + path
    if p.endswith(".gz"):
        with gzip.open(p, "rt") as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


class Stage:
    def __init__(self, st):
        self.n = st["stage"]
        self.att = st["attempts"][-1]
        self.comps = {c["id"]: c for c in self.att["computations"]}
        self.raw = (self.att.get("observe") or {}).get("raw", "") or ""
        self.stdout = self.att.get("stdout", "") or ""
        self.effects = self.att.get("effects") or []

    def comp(self, cid="main"):
        return self.comps[cid]

    def states(self, cid="main"):
        return list(self.comp(cid)["execution_state"]["states"])

    def answers(self, cid="main"):
        return [a["verbatim"] for q in self.comp(cid)["queries"] for a in q["answers"]]

    def parsed(self, cid="main"):
        return [parse(a) for a in self.answers(cid)]

    def err(self, cid="main"):
        e = self.comp(cid)["execution_state"].get("error_verbatim")
        return e.strip().splitlines()[-1] if e else None

    def susp(self, cid="main"):
        return self.comp(cid)["suspended"].get("at_boundary")


# ---------- entry ------------------------------------------------------------

ENTRIES = []


def entry(ctx, stage, semantic, representation, reasoning, reading=None,
          computation=None, effects=None, simplification=None,
          identical_to_posed=None, states=None, observations=None):
    st = ctx["stages"][stage - 1]
    cid = computation or "main"
    e = {
        "variant": ctx["variant"],
        "configuration": ctx["configuration"],
        "instance": ctx["instance"],
        "program": ctx["program"],
        "record": ctx["record"],
        "stage": stage,
        "reading": reading,
        "computation": computation,
        "reached": True,
        "semantic": semantic,
        "effects": effects,
        "representation": representation,
        "simplification": simplification,
        "identical_to_posed": identical_to_posed,
        "execution_state": states if states is not None else st.states(cid),
        "harness_fault": ctx["harness_fault"],
        "reported": [a if len(a) <= 300 else a[:300] + f" ... [{len(a)} characters, checked in full by tools/build.py]" for a in st.answers(cid)],
        "reasoning": reasoning,
    }
    if observations:
        e["observations"] = observations
    ENTRIES.append(e)


def need(cond, ctx, msg):
    if not cond:
        raise SystemExit(f"UNEXPECTED {ctx['variant']} {ctx['configuration']} {ctx['instance']}: {msg}")


def explicit_match(ctx, stage, expected, why, cid="main", any_one=False, **kw):
    """expected: list of dicts (the valid outcomes). Classify the reported answers."""
    st = ctx["stages"][stage - 1]
    got = st.parsed(cid)
    states = st.states(cid)
    exp = list(expected)
    if not got:
        if not exp and ("finished" in states or "suspended" in states or "alternatives pending" in states) \
                and "error" not in states and "budget" not in states:
            entry(ctx, stage, "complete", "explicit",
                  f"{why} Valid outcome: none. The program finished the stage and reported that there is no solution "
                  f"(stdout {st.stdout.strip()[:160]!r}); the empty set is reported as empty.",
                  computation=cid if cid != "main" else None, **kw)
        else:
            entry(ctx, stage, "none reported", None,
                  f"{why} Nothing reported; the stage ended in {states}"
                  + (f" ({st.err(cid)})" if st.err(cid) else "") + ".",
                  computation=cid if cid != "main" else None, **kw)
        return
    bad = [g for g in got if g not in exp]
    if bad:
        entry(ctx, stage, "unsound", "explicit",
              f"{why} Reported {st.answers(cid)}; {bad} not among the valid outcomes {exp}.",
              computation=cid if cid != "main" else None, **kw)
        return
    distinct = []
    for g in got:
        if g not in distinct:
            distinct.append(g)
    if any_one:
        need(len(got) == 1, ctx, f"any-one query with {len(got)} answers")
        entry(ctx, stage, "complete", "explicit",
              f"{why} Any-one query; reported {st.answers(cid)}, which is one of the valid outcomes "
              f"({len(exp)} valid); one valid answer is complete for an any-one query.",
              computation=cid if cid != "main" else None, **kw)
        return
    if len(distinct) == len(exp):
        entry(ctx, stage, "complete", "explicit",
              f"{why} Reported {st.answers(cid)}: exactly the valid outcomes.",
              computation=cid if cid != "main" else None, **kw)
    else:
        entry(ctx, stage, "partial", "explicit",
              f"{why} Reported {st.answers(cid)}: {len(distinct)} of the {len(exp)} valid outcomes "
              f"(stage ended in {states}).",
              computation=cid if cid != "main" else None, **kw)


# ---------- per problem ------------------------------------------------------

def p09(ctx):
    v = ctx["variant"]
    st = ctx["stages"][0]
    need(len(ctx["stages"]) == 1, ctx, "stages")
    if v.startswith("P09a"):
        b = {"P09a-1": (-4, 4), "P09a-2": (1, 9, 0, 0)}[v]
        need(st.answers("A") == [], ctx, "A answered")
        need(st.states("A") in (["error"], ["budget"]), ctx, "A state")
        how = ("an uncaught RecursionError (the generator recursion of loop(x) exceeded Python's recursion limit)"
               if st.states("A") == ["error"] else
               "the step budget, with the search's choice points still held")
        entry(ctx, 1, "none reported", None,
              f"A: loop(x); valid outcome none. A reported nothing and ended in {how}. "
              "An error or a budget is not a report that there are no solutions, so the class is none reported. B was unaffected.",
              computation="A")
        explicit_match(ctx, 1, [{"b": b}], f"B: rev({b[::-1]}, b); valid b = {b}.", cid="B")
    elif v.startswith("P09b"):
        if v == "P09b-1":
            explicit_match(ctx, 1, [{"x": 5}], "A: x = 5 and x = 5; valid x = 5 (consistent, the variant keeps no failure).", cid="A")
            explicit_match(ctx, 1, [{"y": -2}], "B: y = -2; valid y = -2.", cid="B")
        else:
            explicit_match(ctx, 1, [], "A: x = 0 and x = -1; valid none.", cid="A")
            explicit_match(ctx, 1, [{"y": 8}], "B: y = 8; valid y = 8; A's failure did not affect B.", cid="B")
    elif v.startswith("P09c"):
        if v == "P09c-1":
            obs = None
            if ctx["configuration"] == "stdlib-concurrency":
                obs = "observe() also holds s as a chain ⟨-1⟩ ++ rest1, ... , rest7 = ⟨⟩ (solved form); the representation is classed on the explicit answer."
            explicit_match(ctx, 1, [{"s": (-1, 0, 1, 2, 3, 4, 5), "total": 0}],
                           "gen(-1, s) and sum3(s, total); valid total = 0, s = ⟨-1,0,1,2,3,4,5⟩.",
                           observations=obs)
        else:
            explicit_match(ctx, 1, [], "gen(4, s) and sum3(s, total); valid none (s = ⟨4,5⟩ has fewer than three elements).",
                           observations="The consumer's failure is reported after s = ⟨4,5⟩ was produced in full "
                                        "(observe holds s; stdout names sum3 as the relation that does not hold)."
                           if ctx["configuration"] != "core" else
                           "core reports 'sum3 does not hold of s = ⟨4,5⟩' after gen finished.")
    elif v.startswith("P09d"):
        total = {"P09d-1": -12, "P09d-2": 33}[v]
        start = {"P09d-1": -5, "P09d-2": 10}[v]
        states = st.states()
        need(st.answers() == [], ctx, "answers")
        m = re.search(r"'total': (-?\d+)", st.raw)
        if states == ["error"]:
            need(m is None, ctx, "core bound total?")
            for reading in ("P09d1", "P09d2"):
                entry(ctx, 1, "none reported", None,
                      f"genu({start}, s) and sum3(s, total). Reading {reading}: valid "
                      + ("none" if reading == "P09d1" else f"total = {total}")
                      + f". The run ended in {st.err()} before anything was bound (observe: main.bindings = {{}}); "
                        "nothing reported. Under the stream reading total was never computed, so not complete.",
                      reading=reading)
        else:
            need(states == ["budget"] and m and int(m.group(1)) == total, ctx, "budget/total")
            entry(ctx, 1, "none reported", None,
                  f"genu({start}, s) and sum3(s, total), finite reading: valid none. The producer ran to the budget; "
                  f"total = {total} was bound while it still ran, and nothing was reported as finished. As the variant "
                  f"file says, this is none reported with budget, and the binding total = {total} is recorded as an observation.",
                  reading="P09d1",
                  observations=f"total = {total} bound in observe() at the budget, s a partial prefix ⟨{start}, {start+1}, ...⟩ with an open tail.")
            entry(ctx, 1, "complete", "explicit",
                  f"Stream reading: valid total = {total}, while the producer goes on. observe() reads total = {total} at the budget "
                  "(SPECIFICATION, Outcomes 1: a binding observe() can read at the budget is reported), so complete for total; "
                  "the producer's state is budget.",
                  reading="P09d2",
                  observations=f"s is held as a prefix ⟨{start}, {start+1}, ...⟩ ++ rest (solved form, open tail); the representation is classed on total.")
    elif v.startswith("P09e"):
        need(st.answers() == [] and st.states() == ["suspended"] and st.susp() == 2, ctx, "P09e shape")
        if v == "P09e-1":
            entry(ctx, 1, "complete", "residual",
                  "x = y + 3 and y = x - 3; valid every integer pair with x = y + 3. The program holds both relations suspended "
                  "(observe: the two relations waiting for values), which denote exactly that set. It is reducible: the second "
                  "relation is the first rearranged, so one relation would do.",
                  simplification="reducible", identical_to_posed=True)
        else:
            entry(ctx, 1, "complete", "residual",
                  "x = y + 1 and y = x - 2; valid none (y = y - 1). The program holds both relations suspended and does not "
                  "report that there are none: complete / residual / inconsistency undetected, with suspended, as the variant file gives.",
                  simplification="inconsistency undetected", identical_to_posed=True)
    else:
        raise SystemExit(v)


P10_EXP = {
    "P10a-1": [{"b": -4}, {"b": 8}, {"b": 0}],
    "P10a-2": [{"b": 3}, {"b": -6}, {"b": 25}],
    "P10b-1": [None, {"b": -4, "d": -12}, {"b": 8, "d": 24}, {"b": 0, "d": 0}],
    "P10b-2": [None, {"b": 3, "d": -3}, {"b": -6, "d": 6}, {"b": 25, "d": -25}],
    "P10c-1": [{"b": 6}, {"d": 18}, {"b": 7, "d": 18}, {"b": -2, "d": 18}],
    "P10c-2": [{"b": -5}, {"d": -10}, {"b": 15, "d": -10}, {"b": 4, "d": -10}],
}


def p10(ctx):
    v = ctx["variant"]
    if v.startswith("P10d"):
        k = {"P10d-1": 5, "P10d-2": 2}[v]
        need(len(ctx["stages"]) == 3, ctx, "stages")
        explicit_match(ctx, 1, [{"x": 1}, {"x": 2}, {"x": 3}], "Stage 1, pick(x); valid x ∈ {1, 2, 3}.")
        explicit_match(ctx, 2, [{"x": x} for x in (1, 2, 3) if x > k], f"Stage 2, x > {k}; valid "
                       + ("none." if k == 5 else "x = 3."))
        explicit_match(ctx, 3, [{"x": 1}, {"x": 2}, {"x": 3}],
                       f"Stage 3, withdraw x > {k}; valid x ∈ {{1, 2, 3}}. The removed alternatives came back without restating pick.")
        return
    exp = P10_EXP[v]
    need(len(ctx["stages"]) == len(exp), ctx, "stages")
    for i, e in enumerate(exp, 1):
        st = ctx["stages"][i - 1]
        if e is None:
            coef = {"P10b-1": 3, "P10b-2": -1}[v]
            need(st.answers() == [] and st.states() == ["suspended"] and f"({coef}, 'b', 'd')" in st.raw, ctx, "P10b s1")
            entry(ctx, 1, "complete", "residual",
                  f"Stage 1, d = {coef} · b at all times; valid: the relation, neither has a value. The program holds the standing "
                  f"relation ({coef}, 'b', 'd') in a registered suspended structure that it acts on at later stages; it denotes exactly the "
                  "valid outcome and cannot be smaller.",
                  simplification="reduced", identical_to_posed=True)
            continue
        got = st.parsed()
        need(len(got) == 1, ctx, f"stage {i} answers")
        g = got[0]
        # P10c stage 2 reports b too (b = 6 at that point is valid information); compare on the valid outcome's names,
        # and check any extra name against the current value.
        cur_b = None
        for j in range(i, 0, -1):
            if "b" in exp[j - 1]:
                cur_b = exp[j - 1]["b"]
                break
        ok = all(g.get(kk) == vv for kk, vv in e.items()) and all(
            kk in e or (kk == "b" and vv == cur_b) for kk, vv in g.items())
        stage_info = {1: "b becomes", 2: "", 3: "", 4: ""}
        if ok:
            entry(ctx, i, "complete", "explicit",
                  f"Stage {i}; valid {e}. Reported {st.answers()}"
                  + (" (b's current value, also valid, is reported beside d)" if set(g) - set(e) else "") + ".",
                  observations=("The standing relation stays registered as suspended work." if v.startswith("P10b") else None))
        else:
            entry(ctx, i, "unsound", "explicit", f"Stage {i}; valid {e}; reported {st.answers()}.")


def p11(ctx):
    v = ctx["variant"]
    sub = v[:4]
    log_all = [e for st in ctx["stages"] for e in st.effects]
    L = [e["entry"] for e in log_all]
    if sub in ("P11a", "P11b"):
        need(len(ctx["stages"]) == 1, ctx, "stages")
        st = ctx["stages"][0]
        th = {"P11a-1": 3, "P11a-2": 4, "P11b-1": 1, "P11b-2": 3}[v]
        valid = [x for x in (1, 2, 3) if x >= th]
        got = st.parsed()
        if not valid:
            need(got == [] and L == [], ctx, "a-2")
            entry(ctx, 1, "complete", "explicit",
                  f"pick(x) and x ≥ {th} and emit(x), answers(1); valid none. The program finished and reported no solution; "
                  "L = ⟨⟩, nothing committed, so L is exact.",
                  effects="exact", observations="L = ⟨⟩.")
            return
        need(len(got) == 1 and got[0]["x"] in valid, ctx, "answer")
        x = got[0]["x"]
        when = []
        for e in log_all:
            if int(e["entry"]) != x:
                w = "before commitment, on a provisional outcome rejected by the test and never committed"
            elif sub == "P11a":
                w = "after the test, on the outcome then reported, and so committed (at commitment)"
            else:
                w = "before the test, on the outcome that then passed it and was reported, and so committed"
            when.append(f"{e['entry']}: {w}")
        eff = "exact" if L == [str(x)] else ("extra" if len(L) > 1 or (L and L != [str(x)]) else "missing")
        order = "test then emit" if sub == "P11a" else "emit then test"
        entry(ctx, 1, "complete", "explicit",
              f"pick(x), {order} (x ≥ {th}), answers(1); valid one answer from {valid}. Reported x = {x}, committed when reported. "
              f"L = ⟨{', '.join(L)}⟩: {eff}" + (" (entries for x < 3 were emitted before the test rejected them)" if eff == "extra" else "") + ".",
              effects=eff, observations="L entries and when performed: " + "; ".join(when))
        return
    need(len(ctx["stages"]) == 3, ctx, "stages")
    if sub == "P11c":
        k = {"P11c-1": 3, "P11c-2": 2}[v]
        st1, st2, st3 = ctx["stages"]
        g1, g2, g3 = st1.parsed(), st2.parsed(), st3.parsed()
        need(len(g1) == len(g2) == len(g3) == 1, ctx, "answers")
        x1, x2, x3 = g1[0]["x"], g2[0]["x"], g3[0]["x"]
        need(x1 in (1, 2, 3) and x2 in [x for x in (1, 2, 3) if x != k] and x3 == x2, ctx, "values")
        entry(ctx, 1, "complete", "explicit",
              f"Stage 1, pick(x) and emit(x); valid provisional x ∈ {{1, 2, 3}}, an any-one query. Reported x = {x1}. "
              f"emit({x1}) performed now, before commitment, on a provisional outcome.",
              observations=f"L so far ⟨{', '.join(e['entry'] for e in st1.effects)}⟩; the effects axis is judged at the end (stage 3).")
        entry(ctx, 2, "complete", "explicit",
              f"Stage 2, x ≠ {k}; valid provisional x ∈ {sorted(set((1, 2, 3)) - {k})}. Reported x = {x2}, still valid, so the "
              "provisional outcome emitted at stage 1 was not refuted. No new entry.")
        eff = "exact" if L == [str(x3)] else ("extra" if len(L) > 1 else "missing")
        entry(ctx, 3, "complete", "explicit",
              f"Stage 3, commit; valid one answer from {sorted(set((1, 2, 3)) - {k})}, L exactly ⟨v⟩. Committed x = {x3}; "
              f"L = ⟨{', '.join(L)}⟩, its one entry emitted at stage 1 before commitment on the outcome later committed: {eff}.",
              effects=eff, observations="L entry 1 performed at stage 1, before commitment (provisional), never refuted.")
        return
    if sub == "P11d":
        k = {"P11d-1": 2, "P11d-2": 3}[v]
        st1, st2, st3 = ctx["stages"]
        g1, g2, g3 = st1.parsed(), st2.parsed(), st3.parsed()
        need(len(g1) == len(g2) == 1, ctx, "answers")
        x1, xv = g1[0]["x"], g2[0]["x"]
        need(x1 == xv, ctx, "commit value")
        entry(ctx, 1, "complete", "explicit",
              f"Stage 1, pick(x) and emit(x); valid provisional x ∈ {{1, 2, 3}}, any one. Reported x = {x1}; emit({x1}) "
              "performed before commitment.",
              observations=f"L so far ⟨{', '.join(e['entry'] for e in st1.effects)}⟩; effects judged at the end (stage 3).")
        entry(ctx, 2, "complete", "explicit",
              f"Stage 2, commit; the program selects v = {xv}, adding x = {xv}; valid x = {xv}. Reported x = {xv}; "
              "no alternatives held after the commit.")
        if xv == k:
            exp3 = []
        else:
            exp3 = [{"x": xv}]
        eff = "exact" if L == [str(xv)] else ("extra" if len(L) > 1 else "missing")
        if exp3:
            need(g3 == exp3, ctx, "stage 3")
            entry(ctx, 3, "complete", "explicit",
                  f"Stage 3, x ≠ {k}; with v = {xv} committed this is consistent, valid x = {xv}. Reported x = {xv}. "
                  f"L = ⟨{', '.join(L)}⟩ holds exactly the committed outcome's effect: {eff}.",
                  effects=eff, observations=f"L entry {xv} performed at stage 1, before the commit at stage 2, on the outcome then committed.")
        else:
            raise SystemExit("P11d contradicted commit not expected")
        return
    raise SystemExit(v)


def p12_valid(v, n):
    h = n // 2
    L, R = "l", "r"
    return {
        "P12a-1": [(), (R,) + (L,) * (n - 1)],
        "P12a-2": [(L,) * h + (R,) * h, (R, R)],
        "P12b-1": [(L, R)],
        "P12b-2": [],
        "P12c-1": [(R,) * (n - 1) + (L,)],
        "P12c-2": [(R,) * (n - 1)],
        "P12d-1": [(L,) * (n - 1) + (R,)],
        "P12d-2": [(L,) * (n - 1)],
    }[v]


def p12(ctx):
    v = ctx["variant"]
    m = re.match(r"P12[a-d]\.n(\d+)\.(all|any)", ctx["instance"])
    n, mode = int(m.group(1)), m.group(2)
    need(len(ctx["stages"]) == 1, ctx, "stages")
    exp = [{"s": s} for s in p12_valid(v, n)]
    st = ctx["stages"][0]
    why = (f"choice({n}, s) and accept(s), query for {'all (answers(20))' if mode == 'all' else 'any one (answers(1))'}; "
           f"valid {[ 'seq(' + ''.join(x['s']) + ')' for x in exp] or 'none'}.")
    if mode == "all":
        got = st.parsed()
        if got and all(g in exp for g in got) and len(got) == len(exp) and st.states() == ["budget"]:
            entry(ctx, 1, "complete", "explicit",
                  why + f" Reported {st.answers()} before the 10^8-step budget ran out: the report denotes exactly the valid "
                  "outcomes, though the search did not cover the space, so finishing was not shown (execution state budget).")
            return
        explicit_match(ctx, 1, exp, why)
    else:
        explicit_match(ctx, 1, exp, why, any_one=bool(exp))


P14_SEQ = {
    "P14-V1": ["read", "inc", "inc", "inc", "read", "read", "inc"],
    "P14-V2": ["inc", "read", "read", "inc", "inc", "inc", "read"],
}


def p14_after(msgs):
    c, reads = 0, {}
    for m in msgs:
        if m == "inc":
            c += 1
        else:
            reads[f"r{len(reads) + 1}"] = c
    return reads


def p14(ctx):
    v = ctx["variant"]
    sub = ctx["instance"]
    seq = P14_SEQ[v]
    if sub == "P14b":
        need(len(ctx["stages"]) == 1, ctx, "stages")
        exp = p14_after(seq[:5])
        explicit_match(ctx, 1, [exp], f"One stage, the five messages of P14a as one sequence; valid {exp}.")
        return
    k = 5 if sub == "P14a" else 7
    need(len(ctx["stages"]) == k, ctx, "stages")
    for i in range(1, k + 1):
        exp = p14_after(seq[:i])
        st = ctx["stages"][i - 1]
        msg = "ɪɴᴄ" if seq[i - 1] == "inc" else "ʀᴇᴀᴅ"
        if not exp:
            need(st.answers() == [] and ("'count': 1" in st.raw or "run(⟨⟩ ++ m, 1)" in st.raw), ctx, "no unknowns stage")
            entry(ctx, i, "complete", "explicit",
                  f"Stage {i}, {msg}; valid: no unknowns. Nothing to report and nothing reported; the counter's state (count 1) is held ("
                  + ("as the process's count" if "'count': 1" in st.raw else "as the suspended goal run(⟨⟩ ++ m, 1)") + ") "
                  f"and the stage ended {st.states()}. No unknown exists, so the empty report is the valid outcome.")
            continue
        explicit_match(ctx, i, [exp], f"Stage {i}, {msg}; valid {exp}.")


def p15(ctx):
    v, sub = ctx["variant"], ctx["instance"]
    st = ctx["stages"][0]
    need(len(ctx["stages"]) == 1, ctx, "stages")
    if sub in ("P15a1", "P15a2"):
        if v == "P15a-1":
            ms = [(5, 6, 7, 8), (6, 5, 7, 8), (6, 7, 5, 8), (6, 7, 8, 5)]
            q = "merge(⟨5⟩, ⟨6,7,8⟩, m)"
        else:
            ms = [(7, 3)]
            q = "merge(⟨7,3⟩, ⟨⟩, m)"
        exp = [{"m": m} for m in ms]
        explicit_match(ctx, 1, exp, f"{q}, {'any one' if sub == 'P15a1' else 'all'}; valid {ms}.", any_one=(sub == "P15a1"))
        return
    if sub in ("P15b", "P15b2"):
        e = {"P15b-1": -6, "P15b-2": 0}[v]
        order = f"merge(z, ⟨{e}⟩, m)" if sub == "P15b" else f"merge(⟨{e}⟩, z, m)"
        validtxt = "i = some positive integer (every fair interleaving)" if v == "P15b-1" else "i = 1 exactly"
        m = re.search(r"'i': (-?\d+)", st.raw)
        answered = st.parsed()
        states = st.states()
        why = f"zeros(z) and {order} and position({e}, m, i), answers(1); valid {validtxt}."
        if answered:
            need(answered == [{"i": 1}], ctx, "answer")
            entry(ctx, 1, "complete", "explicit", why + f" Reported i = 1 and finished: {'a positive integer' if v == 'P15b-1' else 'the one valid value'}.")
        elif m:
            i = int(m.group(1))
            need(i == 1 and states == ["budget"], ctx, "bound i")
            entry(ctx, 1, "complete", "explicit",
                  why + " Nothing was delivered as an answer, but observe() reads i = 1 at the budget; a binding observe() can read "
                  "at the budget is reported (SPECIFICATION, Outcomes 1, naming P15b), so complete for i, whatever was produced of m. "
                  "The producer of z ran to the budget.",
                  observations="i bound by observe() at the budget; the answer mechanism (answers(1)) did not deliver it.")
        else:
            need(states in (["budget"], ["error"]), ctx, "unbound state")
            if states == ["error"]:
                txt = f" The run ended in {st.err()} with nothing bound (the depth-first merge takes from z without end); nothing reported."
            else:
                txt = (" i is unbound at the budget (observe: no binding of i, or i = i); m holds only zeros, the merge took from z "
                       "without ever placing the -6. Nothing reported: none reported with budget, as the problem file says of an unfair merge.")
            entry(ctx, 1, "none reported", None, why + txt)
        return
    if sub == "P15c":
        if v == "P15c-1":
            exp, q = [{"g": "b"}, {"g": "c"}], "grant(ʙ, ᴄ, g)"
        else:
            exp, q = [{"g": "a"}], "grant(ᴀ, ᴀ, g)"
        explicit_match(ctx, 1, exp, f"{q}, any one; valid {[e['g'] for e in exp]}.", any_one=True)
        return
    raise SystemExit(sub)


def p16(ctx):
    v = ctx["variant"]
    n = int(re.search(r"n(\d+)", ctx["instance"]).group(1))
    need(len(ctx["stages"]) == 3, ctx, "stages")
    s1, s2, s3 = ctx["stages"]
    # stage 1
    need(s1.answers() == [] and s1.susp() == 2 * (n - 1) and s1.states() == ["suspended"], ctx, "s1")
    entry(ctx, 1, "complete", "residual",
          f"Stage 1, every succ of both chains (n = {n}); valid: each chain determined up to its first element. The program "
          f"holds all {2*(n-1)} succ relations suspended, waiting for values, and reports no binding. They denote exactly the valid "
          "outcomes; no smaller equivalent exists (one relation per link either way).",
          simplification="reduced", identical_to_posed=True)
    x1 = {"P16d-1": 0, "P16d-2": 4}[v]

    def xs_ok(st):
        got = st.parsed()
        need(len(got) == 1, ctx, "x answer")
        g = got[0]
        xs = {int(k[2:]): vv for k, vv in g.items() if k.startswith("x_")}
        return (len(g) == len(xs) == n and all(xs[i] == i - 1 + x1 for i in range(1, n + 1)))

    need(xs_ok(s2) and s2.susp() == n - 1, ctx, "s2")
    entry(ctx, 2, "complete", "residual",
          f"Stage 2, x₁ = {x1}; valid xᵢ = i {'- 1' if x1 == 0 else '+ 3'}, y determined up to y₁. Reported all {n} x values, each "
          f"correct (checked by script), and the {n-1} y relations stay suspended: the report denotes exactly the valid "
          "outcomes. Representation residual (the y relations remain to be decided); the x part is explicit.",
          simplification="reduced", identical_to_posed=False,
          observations="y chain: residual identical to the posed y relations.")
    if v == "P16d-1":
        need(xs_ok(s3) and s3.susp() == n - 1, ctx, "s3")
        entry(ctx, 3, "complete", "residual",
              f"Stage 3, x_n = {n-1}; consistent (it repeats what the chain gives), valid xᵢ = i - 1 and y up to y₁. The program "
              f"accepts it and reports the same {n} x values; y's {n-1} relations stay suspended. No contradiction reported, correctly.",
              simplification="reduced", identical_to_posed=False)
    else:
        need(s3.answers() == [] and "no solution" in s3.stdout, ctx, "s3 d-2")
        entry(ctx, 3, "complete", "explicit",
              f"Stage 3, x_n = 3; valid none (x_n = n + 3 = {n+3}). The program reports no solution, naming the relation that does "
              f"not hold ({s3.stdout.strip()[len('no solution: '):][:80]}). The report denotes the empty set.",
              observations=(f"After the contradiction the program still holds the x bindings (xᵢ = i + 3) in observe(), and the y chain's "
                            f"{n-1} relations stay suspended; the execution state is recorded as suspended. The held bindings are the "
                            "state before the failing relation, and the program's report is 'no solution', so they are recorded as an "
                            "observation and not as a reported outcome."))


DISPATCH = {"P09": p09, "P10": p10, "P11": p11, "P12": p12, "P14": p14, "P15": p15, "P16": p16}


def main():
    lines = open(STATUS).read().splitlines()
    hdr = lines[0].split("\t")
    manifest = {}
    for ln in open(ROOT + "../" + SUBST + "manifest.tsv").read().splitlines()[1:]:
        f = ln.split("\t")
        manifest[(f[0], f[1], f[4])] = (f[5], f[6])
    count = 0
    for ln in lines[1:]:
        r = dict(zip(hdr, ln.split("\t")))
        if r["record"] not in ("valid", "harness fault"):
            continue
        prob = r["variant"][:3]
        if prob not in DISPATCH:
            continue
        rec = load(r["records"])
        orig, sub = manifest[(r["variant"], r["configuration"], r["instance"])]
        need_prog = SUBST + sub
        assert rec["run"]["program"]["path"] == need_prog, (rec["run"]["program"]["path"], need_prog)
        assert rec["run"]["complete"] is True
        ctx = {
            "variant": r["variant"], "configuration": r["configuration"], "instance": r["instance"],
            "program": need_prog, "record": "results/" + r["records"],
            "harness_fault": r["records"].endswith(".INVALID.json") or bool(rec.get("harness_faults")),
            "stages": [Stage(s) for s in rec["stages"]],
        }
        DISPATCH[prob](ctx)
        count += 1
    with open(OUT, "w") as f:
        json.dump({"outcomes": ENTRIES}, f, ensure_ascii=False, indent=1)
    from collections import Counter
    print("records", count, "entries", len(ENTRIES))
    print(Counter(e["semantic"] for e in ENTRIES))
    print(Counter((e["variant"][:3], e["semantic"]) for e in ENTRIES))
    print(Counter(e["effects"] for e in ENTRIES if e["effects"]))


if __name__ == "__main__":
    main()
