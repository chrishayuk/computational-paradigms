#!/usr/bin/env python3
"""Check each P16 text's tokens against the problem file, and build its spans.

Reads only results/absys/tokens/absys/*.tokens.tsv. For each text it checks that
the stage relations are exactly those P16 states, in the instance's order, and
writes spans (inclusive) to spans.json beside this script.
"""
import csv, json, math, re, sys, os

REPO = "~/cp-roles/classifier-1D-A"
TOK = REPO + "/results/absys/tokens/absys"
OUT = os.path.dirname(os.path.abspath(__file__))

def load(path):
    with open(path) as f:
        r = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        next(r)
        rows = [(int(a), int(b), c) for a, b, c in r]
    assert [i for i, _, _ in rows] == list(range(len(rows)))
    return [c for _, _, c in rows]

def expected_rel(sub, n, order):
    if sub == "a":
        rel = [("x%d" % i, "x%d" % (i + 1)) for i in range(1, n)]
        if order == "descending":
            rel = rel[::-1]
        elif order == "interleaved":
            rel = [r for k, r in enumerate(rel) if (k + 1) % 2 == 1] + \
                  [r for k, r in enumerate(rel) if (k + 1) % 2 == 0]
        return [rel]
    if sub == "b":
        m = n // 4
        return [[("x%d" % i, "x%d" % (i + 1)) for i in range((c - 1) * m + 1, c * m + 1)]
                for c in range(1, 5)]
    # c, d, d2: x chain then y chain, ascending, one conjunction
    return [[("x%d" % i, "x%d" % (i + 1)) for i in range(1, n)] +
            [("y%d" % i, "y%d" % (i + 1)) for i in range(1, n)]]

def main():
    spans = {}
    report = []
    for fn in sorted(os.listdir(TOK)):
        m = re.match(r"P16(a|b|c|d|d2)\.n(\d+)(?:\.(\w+))?\.ab1\.tokens\.tsv$", fn)
        if not m:
            continue
        sub, n, order = m.group(1), int(m.group(2)), m.group(3)
        t = load(os.path.join(TOK, fn))
        sp = []
        i = 0
        # constants block: NAME = VALUE triples, before succ'
        consts = {}
        while t[i] != "succ'":
            assert t[i + 1] == "=", (fn, i)
            consts[t[i]] = t[i + 2]
            sp.append({"from": i, "to": i + 2, "class": "P",
                       "construct": "constants-block entry %s = %s: the value of a later stage's information, which the harness substitutes into that stage (README 3.9)" % (t[i], t[i + 2]),
                       "rule": "rule 1: removing it changes the stage's information (the name would reach the system as a fresh unknown)"})
            i += 3
        d = ["succ'", "=", "lambda", "a", ",", "b", "begin", "b", "=", "a", "+", "1", "end"]
        assert t[i:i + 13] == d, (fn, t[i:i + 13])
        sp.append({"from": i, "to": i + 12, "class": "P",
                   "construct": "definition of succ: succ'=lambda a, b begin b = a + 1 end (P16 Vocabulary, b = a + 1)",
                   "rule": "rule 1, rule 3 (transcription); rule 8: Absys arithmetic is a relation usable in every direction (SPECIFICATION Arithmetic), so no direction is chosen"})
        i += 13
        got = []
        for blk, rel in enumerate(expected_rel(sub, n, order)):
            assert t[i] == "begin", (fn, i, t[i])
            start = i
            i += 1
            for (a, b) in rel:
                assert t[i:i + 6] == ["succ", "(", a, ",", b, ")"], (fn, i, t[i:i + 6], a, b)
                i += 6
            assert t[i] == "end", (fn, i)
            if sub == "b":
                c = blk + 1
                what = "SPAWN C%d: contributor %d's conjunction begin succ(x%s, ...) ... end, %d applications of succ, ascending" % (c, c, rel[0][0][1:], len(rel))
            else:
                what = "stage 1: one conjunction begin ... end of %d applications of succ, in the %s order" % (len(rel), order or "ascending (x chain, then y chain)")
            sp.append({"from": start, "to": i, "class": "P",
                       "construct": what + "; begin/end is the conjunction connective (rule 10), each application is stage-1 information as the problem states it",
                       "rule": "rule 1; rule 6 (relations the problem states, in its presentation order); rule 10 for begin/end"})
            i += 1
        rest = t[i:]
        j = math.ceil(n / 2)
        if sub == "a":
            exp = [["x%d" % j, "=", "xjk"]]
            info = ["stage 2: x_j = <k>, j = ceil(n/2) = %d" % j]
            assert consts == {"xjk": "0"}
        elif sub == "b":
            mm = n // 4
            exp = [["total", "=", "x1", "+", "x%d" % (mm + 1), "+", "x%d" % (2 * mm + 1), "+", "x%d" % (3 * mm + 1), "+", "x%d" % (4 * mm + 1)],
                   ["x1", "=", "bk"]]
            info = ["stage 2: total = x_1 + x_{m+1} + x_{2m+1} + x_{3m+1} + x_{4m+1}, compound (SPECIFICATION Arithmetic)", "stage 3: x_1 = <k>"]
            assert consts == {"bk": "0"}
        elif sub == "c":
            exp = [["x1", "=", "ck2"], ["y1", "=", "ck3"]]
            info = ["stage 2: x_1 = <k>", "stage 3: y_1 = <k>"]
            assert consts == {"ck2": "0", "ck3": "5"}
        elif sub == "d":
            exp = [["x1", "=", "dk2"], ["x%d" % n, "=", "dk3"]]
            info = ["stage 2: x_1 = <k>", "stage 3: x_n = <k>"]
            assert consts == {"dk2": "0", "dk3": "0"}
        else:
            exp = [["x%d" % n, "=", "x1"]]
            info = ["stage 2 (the problem's stage 3): x_n = x_1"]
            assert consts == {}
        assert rest == [x for e in exp for x in e], (fn, rest)
        for e, w in zip(exp, info):
            sp.append({"from": i, "to": i + len(e) - 1, "class": "P",
                       "construct": w + ": " + " ".join(e),
                       "rule": "rule 1 (the stage's information)"})
            i += len(e)
        assert i == len(t)
        # cover check
        cov = [0] * len(t)
        for s in sp:
            for k in range(s["from"], s["to"] + 1):
                cov[k] += 1
        assert all(c == 1 for c in cov), fn
        spans["absys/" + fn[:-len(".tokens.tsv")]] = sp
        report.append("%s\t%d tokens\t%d spans\tOK" % (fn, len(t), len(sp)))
    json.dump(spans, open(os.path.join(OUT, "spans.json"), "w"), indent=1)
    print("\n".join(report))

main()
