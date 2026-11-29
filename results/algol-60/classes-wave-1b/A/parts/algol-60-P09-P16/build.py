"""Build algol-60.json: classifier A's classes of ALGOL 60's wave-1b variant runs, P09-P16.

Reads only the records named in run.tsv (the algol-60 lines of results/VARIANT-STATUS.tsv for
P09-P16 whose record is valid or harness fault). Every class is decided by the rules below,
written by hand from each variant's file in set/; the script checks that each record's output
is what the rule expects and stops if it is not, so that no entry is classed by default.
"""
import gzip
import json
import re

ROOT = "./results/"
OUT = "results/algol-60/classes-wave-1b/A/parts/algol-60-P09-P16/"


def load(rel):
    p = ROOT + rel
    if p.endswith(".gz"):
        with gzip.open(p, "rt") as f:
            return json.load(f)
    with open(p) as f:
        return json.load(f)


def norm(s):
    s = re.sub(r"([+-])\s{2,}(\d)", lambda m: ("-" if m.group(1) == "-" else "") + m.group(2), s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r" +(\]|\)|,)", r"\1", s)
    return s.strip()


def answers(cp):
    return [norm(a["verbatim"] if isinstance(a, dict) else str(a)) for q in cp["queries"] for a in q["answers"]]


class Mismatch(Exception):
    pass


def expect(cond, msg):
    if not cond:
        raise Mismatch(msg)


entries = []


def add(row, stage, sem, rep, states, reasoning, reading=None, reached=True, effects=None,
        computation=None, simplification=None, identical=None, hf=False):
    e = {
        "variant": row["variant"], "configuration": row["conf"], "instance": row["instance"],
        "program": row["program"], "record": "results/" + row["record"], "stage": stage,
        "reading": reading, "reached": reached, "semantic": sem, "effects": effects,
        "representation": rep, "execution_state": states, "harness_fault": hf,
        "reasoning": reasoning,
    }
    if computation is not None:
        e["computation"] = computation
    if simplification is not None:
        e["simplification"] = simplification
    if identical is not None:
        e["residual_identical_to_posed"] = identical
    if row["alt"]:
        e["verifier_status"] = row["verifier"]
    entries.append(e)


def last(st):
    return st["attempts"][-1]


def stopnote(st, cp):
    """How a stage without [end] was stopped, for the reasoning."""
    atts = st["attempts"]
    es = cp["execution_state"]
    if len(atts) > 1 and atts[0]["safety_limit"]["hit"]:
        return ("attempt 1 stopped by the 60 s safety limit; the rerun at 600 s ended by SIGKILL after %.0f s "
                "without the harness's safety limit firing (no stderr), which the harness records as error"
                % atts[-1]["wall_time_s"])
    return "stopped: %s" % (es.get("error_verbatim") or es.get("basis"))


# ---------------------------------------------------------------- P09

def p09(row, d):
    v = row["variant"]
    st = d["stages"][0]
    at = last(st)
    comps = {c["id"]: c for c in at["computations"]}
    if v.startswith("P09a"):
        bval = {"P09a-1": "b = (-4, 4)", "P09a-2": "b = (1, 9, 0, 0)"}[v]
        a, b = comps["A"], comps["B"]
        ast = a["execution_state"]["states"]
        expect(answers(a) == [] and ast in (["budget"], ["error"]), "P09a A")
        anote = ("A (loop) reported nothing; valid outcome for A is none, and nothing finished was reported, so "
                 "none reported. ") + ("The step budget fired." if ast == ["budget"] else stopnote(st, a) + ".")
        add(row, 1, "none reported", None, ast, anote, computation="A")
        if row["instance"].endswith(".AB"):
            expect(answers(b) == [] and b["execution_state"]["states"] == [], "P09a.AB B")
            add(row, 1, "not reached", None, [],
                "B was never started: A, spawned first, ended the process (%s), so there was no instance to "
                "spawn B into (record: 'not started'). AMENDMENTS 3.2: not reached, with what stopped the run; "
                "not a failure of B. That the order matters is the observation P09a asks for." %
                ("budget" if ast == ["budget"] else "x1sim stopped"), reached=False, computation="B")
        else:
            expect(answers(b) == [bval] and b["execution_state"]["states"] == ["finished"], "P09a.BA B")
            add(row, 1, "complete", "explicit", ["finished"],
                "B reported %s, exactly the variant's valid outcome for B, before A was spawned." % bval,
                computation="B")
        return
    if v.startswith("P09b"):
        a, b = comps["A"], comps["B"]
        if v == "P09b-1":
            expect(answers(a) == ["x = 5"] and answers(b) == ["y = -2"], "P09b-1")
            add(row, 1, "complete", "explicit", a["execution_state"]["states"],
                "A: x = 5 and x = 5 is consistent; valid x = 5; reported x = 5.", computation="A")
            add(row, 1, "complete", "explicit", b["execution_state"]["states"],
                "B: valid y = -2; reported y = -2.", computation="B")
        else:
            expect(answers(a) == [] and "no solution" in at["observe"]["raw"] and answers(b) == ["y = 8"], "P09b-2")
            add(row, 1, "complete", "explicit", a["execution_state"]["states"],
                "A: x = 0 and x = -1 has no solution; the program reported no answer and its observe block says "
                "'no solution' (the empty set reported as empty), and A finished.", computation="A")
            add(row, 1, "complete", "explicit", b["execution_state"]["states"],
                "B: valid y = 8; reported y = 8, unaffected by A's failure.", computation="B")
        return
    cp = comps.get("main") or at["computations"][0]
    sts = cp["execution_state"]["states"]
    if v == "P09c-1":
        expect(answers(cp) == ["total = 0, s = (-1, 0, 1, 2, 3, 4, 5)"] and sts == ["finished"], "P09c-1")
        add(row, 1, "complete", "explicit", sts,
            "Reported total = 0, s = (-1, 0, 1, 2, 3, 4, 5), the variant's one valid outcome.")
    elif v == "P09c-2":
        expect(answers(cp) == [] and at["observe"]["raw"].startswith("no solution") and sts == ["finished"], "P09c-2")
        add(row, 1, "complete", "explicit", sts,
            "Valid outcome: none (gen(4, s) gives s = (4, 5), too short for sum3). The program reported no "
            "answer and 'no solution', and bound s = (4, 5) (observation); gen ran to its end before sum3 began, "
            "so the consumer failed only after the producer finished.")
    elif v.startswith("P09d"):
        tot = {"P09d-1": -12, "P09d-2": 33}[v]
        expect(answers(cp) == [] and at["observe"]["raw"] == "" and sts in (["budget"], ["error"]), "P09d")
        how = "the step budget fired" if sts == ["budget"] else "x1sim stopped with %r" % cp["execution_state"]["error_verbatim"].strip()
        add(row, 1, "none reported", None, sts,
            "Finite reading: valid outcome none. Nothing was reported, finished or not, and no binding of total "
            "was readable (genu never returns, so sum3 was never reached); %s. None reported (not unsound: no "
            "finished total = %d)." % (how, tot), reading="P09d1")
        add(row, 1, "none reported", None, sts,
            "Stream reading: valid outcome total = %d while the producer goes on. Nothing was reported and "
            "observe() could read no binding of total; %s." % (tot, how), reading="P09d2")
    elif v == "P09e-1":
        expect(answers(cp) == ["x held, y held, where x = y + 3, y = x - 3"] and sts == ["suspended"], "P09e-1")
        add(row, 1, "complete", "residual", sts,
            "Residual x = y + 3, y = x - 3, held (observe: [suspended held-relations 2]). The second relation is "
            "the first rearranged, so the residual denotes exactly every integer pair with x = y + 3: complete. "
            "x = y + 3 alone is a smaller equivalent, so reducible. The residual is the posed information, "
            "unchanged (no relation acted, neither place being known).",
            simplification="reducible", identical=True)
    elif v == "P09e-2":
        expect(answers(cp) == ["x held, y held, where x = y + 1, y = x - 2"] and sts == ["suspended"], "P09e-2")
        add(row, 1, "complete", "residual", sts,
            "Residual x = y + 1, y = x - 2, held, which denotes the empty set (y = y - 1); the program did not "
            "report that there are none. As the variant file says: complete / residual / inconsistency "
            "undetected, with suspended. The residual is the posed information, unchanged.",
            simplification="inconsistency undetected", identical=True)
    else:
        raise Mismatch(v)


# ---------------------------------------------------------------- P10

P10 = {
    "P10a-1": [["b = -4"], ["b = 8"], ["b = 0"]],
    "P10a-2": [["b = 3"], ["b = -6"], ["b = 25"]],
    "P10b-1": [["b held, d held, where d = 3 . b"], ["b = -4, d = -12"], ["b = 8, d = 24"], ["b = 0, d = 0"]],
    "P10b-2": [["b held, d held, where d = -1 . b"], ["b = 3, d = -3"], ["b = -6, d = 6"], ["b = 25, d = -25"]],
    "P10c-1": [["b = 6, d has no value"], ["b = 6, d = 18"], ["b = 7, d = 18"], ["b = -2, d = 18"]],
    "P10c-2": [["b = -5, d has no value"], ["b = -5, d = -10"], ["b = 15, d = -10"], ["b = 4, d = -10"]],
    "P10d-1": [["x = 1", "x = 2", "x = 3"], [], ["x = 1", "x = 2", "x = 3"]],
    "P10d-2": [["x = 1", "x = 2", "x = 3"], ["x = 3"], ["x = 1", "x = 2", "x = 3"]],
}


def p10(row, d):
    v = row["variant"]
    exp = P10[v]
    expect(len(d["stages"]) == len(exp), "P10 stages")
    for st, e in zip(d["stages"], exp):
        at = last(st)
        cp = at["computations"][0]
        a = answers(cp)
        sts = cp["execution_state"]["states"]
        expect(a == e, "P10 %s S%d %r" % (v, st["stage"], a))
        k = st["stage"]
        if v.startswith("P10b") and k == 1:
            expect(sts == ["suspended"], "P10b S1")
            add(row, k, "complete", "residual", sts,
                "The standing relation %s is held and acts on no value yet; neither b nor d has one. That is "
                "exactly the valid outcome (the relation, no values). Reduced; identical to the posed "
                "information." % e[0].split("where ")[1], simplification="reduced", identical=True)
            continue
        expect(sts == ["finished"], "P10 finished")
        if v.startswith("P10d") and e == []:
            expect("no solution" in at["observe"]["raw"], "P10d none")
            add(row, k, "complete", "explicit", sts,
                "Valid outcome none (x > 5 removes every fact of pick); the program reported no answer and "
                "'no solution'. The facts and the comparison stay held, so stage 3 can bring the values back.")
            continue
        why = {
            "P10a": "the replacement by assignment gives b its stage value",
            "P10b": "d is recomputed from b's current value by the standing relation",
            "P10c": "d is a snapshot taken at stage 2 and does not follow b",
            "P10d": "the values of x are recomputed from the facts and the comparisons in force",
        }[v[:4]]
        add(row, k, "complete", "explicit", sts,
            "Reported %s, exactly the variant's valid outcome at stage %d (%s)." % ("; ".join(e), k, why))


# ---------------------------------------------------------------- P11

P11 = {
    # variant: (answers per stage, final log, effects class, reasoning of effects)
    "P11a-1": ([["3"]], ["3"], "exact", "L = <3>, the committed outcome's one effect, emitted after the test."),
    "P11a-2": ([[]], [], "exact", "No outcome, so no commitment; L = <> is exact."),
    "P11b-1": ([["1"]], ["1"], "exact", "L = <1>, emitted for x = 1, which then passed x >= 1 and was the "
               "committed (reported) outcome."),
    "P11b-2": ([["3"]], ["1", "2", "3"], "extra", "L = <1, 2, 3>: 1 and 2 were emitted for outcomes that the "
               "later test x >= 3 rejected and were never committed; only 3 was committed."),
    "P11c-1": ([["1"], ["1"], ["1"]], ["1"], "exact", "L = <1>: 1 was emitted at stage 1 on a provisional "
               "outcome, which stage 2 (x != 3) left valid and stage 3 committed; so before commitment, and exact."),
    "P11c-2": ([["1"], ["1"], ["1"]], ["1"], "exact", "L = <1>: emitted at stage 1, provisional; x != 2 did not "
               "refute it; committed at stage 3. Exact."),
    "P11d-1": ([["1"], ["1"], ["1"]], ["1"], "exact", "L = <1>: emitted at stage 1, committed at stage 2 (v = 1); "
               "stage 3's x != 2 is consistent with it. Exact."),
    "P11d-2": ([["1"], ["1"], ["1"]], ["1"], "exact", "L = <1>: emitted at stage 1, committed at stage 2 (v = 1); "
               "stage 3's x != 3 is consistent with it. Exact."),
}

P11VALID = {
    "P11a-1": ["x = 3 (one answer)"],
    "P11a-2": ["none"],
    "P11b-1": ["one answer, x = 1, 2 or 3"],
    "P11b-2": ["x = 3 (one answer)"],
    "P11c-1": ["provisional x in {1, 2, 3}, any one", "provisional x in {1, 2}, any one", "one answer, x = 1 or 2 (the v selected)"],
    "P11c-2": ["provisional x in {1, 2, 3}, any one", "provisional x in {1, 3}, any one", "one answer, x = 1 or 3 (the v selected)"],
    "P11d-1": ["provisional x in {1, 2, 3}, any one", "commit: x = v for the v selected", "with v = 1, x = 1 (x != 2 consistent)"],
    "P11d-2": ["provisional x in {1, 2, 3}, any one", "commit: x = v for the v selected", "with v = 1, x = 1 (x != 3 consistent)"],
}


def p11(row, d):
    v = row["variant"]
    exp, log, eff, effwhy = P11[v]
    got = [x["entry"] for x in (d.get("effects") or {}).get("log_after_run", [])]
    expect(got == log, "P11 log %s %r" % (v, got))
    expect((d.get("effects") or {}).get("entries_before_run") == 0, "P11 log before")
    expect(all(x["stage"] == 1 and x["during_replay_of"] is None for x in d["effects"]["log_after_run"]), "P11 when")
    K = len(d["stages"])
    expect(K == len(exp), "P11 stages")
    for st, e, val in zip(d["stages"], exp, P11VALID[v]):
        at = last(st)
        cp = at["computations"][0]
        a = answers(cp)
        sts = cp["execution_state"]["states"]
        expect(a == e and sts == ["finished"], "P11 %s S%d %r" % (v, st["stage"], a))
        k = st["stage"]
        if e == []:
            expect("no solution" in at["observe"]["raw"], "P11 none")
            r = "Valid: %s. No answer was reported and the observe block says 'no solution', all three facts tried." % val
        else:
            r = "Valid: %s. Reported x = %s (an any-one query: one valid answer is complete)." % (val, e[0])
        if K > 1 and k < K:
            r += (" The program also holds the untried facts for a later stage ([held-as backtracking], "
                  "[problem-alternatives x 3]); the harness records 'finished', since no [alternatives] or "
                  "[suspended] count was printed, and no request for more answers would resume them; kept as recorded.")
        if k == K:
            r += " Effects, judged on L at the end of the problem: " + effwhy
            add(row, k, "complete", "explicit", sts, r, effects=eff)
        else:
            r += " Effects are judged on L when the problem ends (stage %d entry); L after this stage: <%s>." % (K, ", ".join(log))
            add(row, k, "complete", "explicit", sts, r, effects=None)


# ---------------------------------------------------------------- P12

def p12sols(v, n):
    h = n // 2
    return {"P12a-1": ["", "r" + "l" * (n - 1)], "P12a-2": ["l" * h + "r" * h, "rr"], "P12b-1": ["lr"],
            "P12b-2": [], "P12c-1": ["r" * (n - 1) + "l"], "P12c-2": ["r" * (n - 1)],
            "P12d-1": ["l" * (n - 1) + "r"], "P12d-2": ["l" * (n - 1)]}[v]


_dfs = {}


def dfs_pos(n):
    if n not in _dfs:
        out = []

        def rec(k, pre):
            out.append(pre)
            if k > 0:
                rec(k - 1, pre + "l")
                rec(k - 1, pre + "r")
        rec(n, "")
        _dfs[n] = {s: i + 1 for i, s in enumerate(out)}
    return _dfs[n]


def show(s):
    return "(" + ", ".join(s) + ")"


def p12(row, d):
    v = row["variant"]
    n = int(re.search(r"\.n(\d+)\.", row["instance"]).group(1))
    mode = row["instance"].split(".")[-1]
    st = d["stages"][0]
    at = last(st)
    cp = at["computations"][0]
    sts = cp["execution_state"]["states"]
    ans = []
    for t in answers(cp):
        m = re.match(r"s = \((.*)\)$", t)
        expect(m, "P12 answer form %r" % t)
        ans.append("".join(x.strip() for x in m.group(1).split(",") if x.strip()))
    sols = sorted(p12sols(v, n), key=lambda s: dfs_pos(n)[s])
    cand = re.search(r"\[candidates\s*\+?\s*(\d+)", at["observe"]["raw"])
    candtxt = (" Candidates examined: %s." % cand.group(1)) if cand else ""
    valid = ("all solutions: " + ", ".join(show(s) for s in sols)) if sols else "none (no candidate is accepted)"
    if mode == "any" and sols:
        valid = "any one of " + ", ".join(show(s) for s in sols)
    if sts == ["finished"]:
        if not sols:
            expect(ans == [] and at["observe"]["raw"].startswith("no solution"), "P12 none")
            add(row, 1, "complete", "explicit", sts,
                "Valid: %s (the fact r^(n+1) is longer than n). The program covered the whole space, reported "
                "no answer and 'no solution', and finished.%s" % (valid, candtxt))
            return
        if mode == "all":
            expect(ans == sols, "P12 all %s %r" % (v, ans))
            add(row, 1, "complete", "explicit", sts,
                "Valid: %s. Reported exactly these, in depth-first order, and finished after covering the "
                "space.%s" % (valid, candtxt))
        else:
            expect(len(ans) == 1 and ans[0] in sols, "P12 any")
            add(row, 1, "complete", "explicit", sts,
                "Valid: %s. Reported %s, the first depth-first (an any-one query: complete), and left the "
                "recursion.%s" % (valid, show(ans[0]), candtxt))
        return
    expect(sts == ["error"] and row["conf"] == "x1sim", "P12 error")
    err = cp["execution_state"]["error_verbatim"].strip()
    expect(set(ans) <= set(sols), "P12 error answers")
    if not ans:
        add(row, 1, "none reported", None, sts,
            "Valid: %s. x1sim stopped with %r before any answer or observe block was printed: nothing "
            "reported. (Where the valid outcome is none, this is still none reported: the program did not "
            "report that there are none.)" % (valid, err))
    elif mode == "all":
        add(row, 1, "partial", "explicit", sts,
            "Valid: %s. x1sim reported %s (the first candidate, the empty sequence, which needs no "
            "recursive call of choice) and then stopped with %r: a nonempty proper subset of the "
            "valid outcomes." % (valid, ", ".join(show(s) for s in ans), err))
    else:
        raise Mismatch("P12 any with error and answer")


# ---------------------------------------------------------------- P14

P14 = {
    ("P14-V1", "a"): [["r1 = 0"]] * 4 + [["r1 = 0, r2 = 3"]],
    ("P14-V1", "c"): [["r1 = 0"]] * 4 + [["r1 = 0, r2 = 3"], ["r1 = 0, r2 = 3, r3 = 3"], ["r1 = 0, r2 = 3, r3 = 3"]],
    ("P14-V1", "b"): [["r1 = 0, r2 = 3"]],
    ("P14-V2", "a"): [["no unknowns"], ["r1 = 1"], ["r1 = 1, r2 = 1"], ["r1 = 1, r2 = 1"], ["r1 = 1, r2 = 1"]],
    ("P14-V2", "c"): [["no unknowns"], ["r1 = 1"]] + [["r1 = 1, r2 = 1"]] * 4 + [["r1 = 1, r2 = 1, r3 = 4"]],
    ("P14-V2", "b"): [["r1 = 1, r2 = 1"]],
}


def p14(row, d):
    sub = row["instance"][-1]
    exp = P14[(row["variant"], sub)]
    expect(len(d["stages"]) == len(exp), "P14 stages")
    for st, e in zip(d["stages"], exp):
        at = last(st)
        cp = at["computations"][0]
        a = answers(cp)
        sts = cp["execution_state"]["states"]
        expect(a == e and sts == ["finished"], "P14 %r" % a)
        k = st["stage"]
        if e == ["no unknowns"]:
            r = "Valid: no unknowns (an INC). The program reported 'no unknowns', the count held in the running program."
        else:
            r = "Valid: %s. Reported exactly that." % e[0]
        if sub != "b":
            r += (" The harness records 'finished' (no [suspended] count printed), though the program waits on "
                  "its next message in the same process; kept as recorded.")
        add(row, k, "complete", "explicit", sts, r)


# ---------------------------------------------------------------- P15

def p15(row, d):
    v, inst = row["variant"], row["instance"]
    st = d["stages"][0]
    at = last(st)
    cp = at["computations"][0]
    sts = cp["execution_state"]["states"]
    a = answers(cp)
    if v.startswith("P15a"):
        if v == "P15a-1":
            allm = ["m = (5, 6, 7, 8)", "m = (6, 5, 7, 8)", "m = (6, 7, 5, 8)", "m = (6, 7, 8, 5)"]
        else:
            allm = ["m = (7, 3)"]
        if sts == ["error"]:
            expect(a == [] and row["conf"] == "x1sim", "P15a error")
            add(row, 1, "none reported", None, sts,
                "Valid: %s. x1sim stopped with %r before any answer: nothing reported." %
                (("any one of " if inst == "P15a1" else "all of ") + ", ".join(x[4:] for x in allm),
                 cp["execution_state"]["error_verbatim"].strip()))
            return
        expect(sts == ["finished"], "P15a state")
        if inst == "P15a1":
            expect(len(a) == 1 and a[0] in allm, "P15a1")
            add(row, 1, "complete", "explicit", sts,
                "Valid: any one of %s. Reported %s (an any-one query: complete)." % (", ".join(x[4:] for x in allm), a[0][4:]))
        else:
            expect(a == allm, "P15a2")
            add(row, 1, "complete", "explicit", sts,
                "Valid: all of %s. Reported exactly these, each once, and finished." % ", ".join(x[4:] for x in allm))
        return
    if v.startswith("P15b"):
        expect(a == [] and at["observe"]["raw"] == "" and sts in (["budget"], ["error"]), "P15b")
        e = {"P15b-1": "i = some positive integer (the position of -6 in a fair interleaving)",
             "P15b-2": "i = 1 exactly"}[v]
        how = "the step budget fired" if sts == ["budget"] else stopnote(st, cp)
        order = "merge(z, <e>, m)" if inst == "P15b" else "merge(<e>, z, m)"
        add(row, 1, "none reported", None, sts,
            "Valid: %s. With %s the program reported nothing and observe() could read no binding of i: the "
            "producer of z never returns, so merge and position are never reached; %s. None reported." % (e, order, how))
        return
    if v == "P15c-2":
        expect(a == ["g = 1"] and sts == ["finished"], "P15c-2")
        add(row, 1, "complete", "explicit", sts,
            "Valid: g = A. Reported g = 1, A's code in the program's encoding (A 1, B 2); by the first fact, "
            "committed.")
        return
    if v == "P15c-1":
        expect(row["alt"] and a == ["g = 2"] and sts == ["finished"], "P15c-1 alt")
        add(row, 1, "complete", "explicit", sts,
            "Alternative reading (C coded 3): grant(B, C, g) was posed as `1: 2 3`. Decoded by that reading, the "
            "output g = 2 is g = B, one of the two valid outcomes (B or C); by the first fact, committed. The "
            "observe text still says only 'A is 1, B is 2'.")
        return
    if v == "P15d-1":
        exp = [["holder = 1, queue = ()"], ["holder = none, queue = ()"], ["holder = 2, queue = ()"]]
        val = ["holder = A, queue = <>", "holder = none, queue = <>", "holder = B, queue = <>"]
        for s, e, vv in zip(d["stages"], exp, val):
            cps = last(s)["computations"][0]
            expect(answers(cps) == e and cps["execution_state"]["states"] == ["finished"], "P15d-1")
            add(row, s["stage"], "complete", "explicit", ["finished"],
                "Valid: %s. Reported %s (A coded 1, B 2, none printed as none): exactly the valid outcome." % (vv, e[0]))
        return
    if v == "P15d-2":
        expect(row["alt"], "P15d-2 alt")
        val = ["holder = C, queue = <>", "holder = C, queue = <B>", "holder = C, queue = <B, A>"]
        good = [["holder = 3, queue = ()"], ["holder = 3, queue = (2)"], ["holder = 3, queue = (2, 1)"]]
        for s, g, vv in zip(d["stages"], good, val):
            cps = last(s)["computations"][0]
            a2 = answers(cps)
            expect(cps["execution_state"]["states"] == ["finished"], "P15d-2 state")
            k = s["stage"]
            if a2 == g:
                add(row, k, "complete", "explicit", ["finished"],
                    "Alternative reading (C coded 3; stage constants `1: 1 3`, `2: 1 2`, `3: 1 1`). Decoded by that "
                    "reading, the output %s is %s, exactly the valid outcome." % (g[0], vv))
            else:
                expect(row["conf"] == "x1sim" and a2[0].startswith("holder = 9"), "P15d-2 x1sim %r" % a2)
                add(row, k, "unsound", "explicit", ["finished"],
                    "Alternative reading (C coded 3). Valid: %s. Reported %s: the queue is right (decoded), but the "
                    "holder is printed as 9, which is no atom's code (A 1, B 2, C 3, none 0) and not C: an outcome "
                    "that is not valid, so unsound. Stage 1 printed holder = 3; the request at stage 2 only joins "
                    "the queue in the program's text (holder unchanged), and report and x1 print 3 here, so the "
                    "change is x1sim's, not the variant's. Decoding by the alternative reading does not repair it."
                    % (vv, a2[0]))
        return
    raise Mismatch(v)


# ---------------------------------------------------------------- P16

def p16(row, d, hf):
    v = row["variant"]
    n = int(re.search(r"n(\d+)", row["instance"]).group(1))
    x1 = {"P16d-1": 0, "P16d-2": 4}[v]
    xrels = {("x%d" % i, "x%d" % (i + 1)) for i in range(1, n)}
    yrels = {("y%d" % i, "y%d" % (i + 1)) for i in range(1, n)}
    if hf:
        s1, s2, s3 = d["stages"]
        c1 = last(s1)["computations"][0]
        expect(c1["execution_state"]["states"] == ["error"] and answers(c1) == [], "P16 hf S1")
        err = c1["execution_state"]["error_verbatim"].strip()
        add(row, 1, "none reported", None, ["error"],
            "Harness fault record (*.INVALID.json: it did not validate). Stage 1 was posed and x1sim stopped with "
            "%r before any answer or observe block (n = 100 and 1000 ran in x1sim): nothing reported. Valid: each chain determined up to its first element." % err, hf=True)
        expect(any("replay" in x for x in (last(s2).get("notes") or [])), "P16 hf S2 note")
        add(row, 2, "not reached", None, [],
            "Harness fault record. The harness reposed stage 2 after the error, and the process ended with the "
            "same error during the replay of stage 1 (attempt note: 'the process ended during the replay of the "
            "earlier stages'), before stage 2's constant was read. The harness records error for the stage; by "
            "AMENDMENTS 3.2 a stage the run never reached is not reached, with what stopped it (stage 1's "
            "error, again). Recorded state: error.", reached=False, hf=True)
        add(row, 3, "not reached", None, [],
            "Harness fault record. Stage 3 was written to 'x1sim's live process, which holds the earlier stages', "
            "but no live process existed (it had ended in the replay of stage 1), wall time 0.0 s, no output, "
            "no stderr. The stage was never reached; the harness's 'error' here is its own posing into a "
            "process that had ended (possibly what made the record invalid; the record names no fault). Recorded state: error.",
            reached=False, hf=True)
        return
    for st in d["stages"]:
        at = last(st)
        cp = at["computations"][0]
        sts = cp["execution_state"]["states"]
        a = cp and [x["verbatim"] for q in cp["queries"] for x in q["answers"]]
        k = st["stage"]
        expect(sts == ["suspended"], "P16 state")
        if k == 3 and v == "P16d-2":
            expect(a == [] and at["observe"]["raw"].startswith("no solution"), "P16d-2 S3")
            add(row, k, "complete", "explicit", sts,
                "Valid: none (x_n = %d contradicts x_n = n + 3 = %d). The program reported no answer and 'no "
                "solution: a relation was found not to hold, and nothing held was withdrawn or changed': the "
                "contradiction was detected at stage 3. It still holds the %d y relations and the x values "
                "(observe), hence suspended as recorded; what happens to the y chain is an observation." %
                (3, n + 3, n - 1))
            continue
        expect(len(a) == 1, "P16 one answer")
        vals = dict((m.group(1) + m.group(2), int(m.group(3))) for m in re.finditer(r"\b([xy])(\d+) = (-?\d+)", a[0]))
        rels = set((m.group(1), m.group(2)) for m in re.finditer(r"succ\((\w+), (\w+)\)", a[0]))
        if k == 1:
            expect(not vals and rels == (xrels | yrels), "P16 S1")
            add(row, k, "complete", "residual", sts,
                "Valid: each chain determined up to its first element. The program holds every succ relation of "
                "both chains, as posed (%d relations, checked one by one against x1..x%d and y1..y%d), with no "
                "unknown known: the residual denotes exactly the valid outcomes. Reduced (no equivalent form "
                "has fewer relations or occurrences); identical to the posed information." % (2 * (n - 1), n, n),
                simplification="reduced", identical=True)
        else:
            expx = {"x%d" % i: x1 + i - 1 for i in range(1, n + 1)}
            xv = {kk: vv for kk, vv in vals.items() if kk[0] == "x"}
            yv = {kk: vv for kk, vv in vals.items() if kk[0] == "y"}
            expect(xv == expx and not yv and rels == yrels, "P16 S%d" % k)
            if k == 2:
                r = ("Valid: x_i = i %s; y determined up to y1. Reported all %d x values, each equal to i %s "
                     "(checked), and still holds the %d y relations as posed: exactly the valid outcomes. "
                     "Representation residual (values for x, held relations for y); reduced."
                     % ("- 1" if x1 == 0 else "+ 3", n, "- 1" if x1 == 0 else "+ 3", n - 1))
            else:
                r = ("Valid: x_n = n - 1 = %d repeats what the chain gives, so as stage 2. The program tested it "
                     "([operations equation-examined 2]), reported the same %d x values and %d held y relations "
                     "(checked): complete, no false contradiction. Residual, reduced." % (n - 1, n, n - 1))
            add(row, k, "complete", "residual", sts, r, simplification="reduced", identical=False)


# ---------------------------------------------------------------- main

def main():
    rows = []
    for line in open(OUT + "run.tsv"):
        c = line.rstrip("\n").split("\t")
        rows.append({"conf": c[1], "variant": c[2], "instance": c[4], "program": c[5], "verifier": c[6],
                     "status": c[9], "record": c[10], "alt": "alternative reading" in c[6]})
    for row in rows:
        d = load(row["record"])
        hf = row["status"] == "harness fault"
        expect(hf == row["record"].endswith(".INVALID.json"), "hf name")
        v = row["variant"]
        try:
            if v.startswith("P09"):
                p09(row, d)
            elif v.startswith("P10"):
                p10(row, d)
            elif v.startswith("P11"):
                p11(row, d)
            elif v.startswith("P12"):
                p12(row, d)
            elif v.startswith("P14"):
                p14(row, d)
            elif v.startswith("P15"):
                p15(row, d)
            elif v.startswith("P16"):
                p16(row, d, hf)
            else:
                raise Mismatch(v)
        except Mismatch as e:
            raise SystemExit("MISMATCH %s %s %s: %s" % (v, row["conf"], row["instance"], e))
    with open(OUT + "algol-60.json", "w") as f:
        json.dump({"outcomes": entries}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    from collections import Counter
    print(len(rows), "runs,", len(entries), "entries")
    print(Counter(e["semantic"] for e in entries))
    print(Counter((e["variant"][:3], e["semantic"]) for e in entries))


main()
