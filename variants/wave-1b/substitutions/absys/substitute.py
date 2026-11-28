#!/usr/bin/env python3
"""Verifier, wave 1b, Absys: substitute each hidden variant's constants into
the constants block of every program it applies to, and nothing else.

Reads the programs from the clone (read-only) and writes only under OUT.
Writes OUT/programs/<configuration>/<variant>/<path>, OUT/manifest.tsv and
OUT/substitutions.json (the list of files written, for the check loop).
"""
import json, os, re, sys

CLONE = "."
OUT = "variants/wave-1b/substitutions/absys"
CONFIGS = ["absys", "absys-depth-first", "absys-wake-back"]

def L69(*xs):            # a 1969 list
    return "[" + ";".join(str(x) for x in xs) + "]"
def L90(*xs):            # a 1990 list
    return "[" + ", ".join(str(x) for x in xs) + "]"
A = "'a'"; R = "'r'"; Lq = "'l'"

entries = []   # (variant, problem, sub, program_rel, [instances], subs or None, note)

def add(variant, sub, progs, subs=None, note=""):
    """progs: list of (program path within the configuration, [instances])."""
    for prog, insts in progs:
        entries.append((variant, sub[:3], sub, prog, insts, subs, note))

def one(sub, fname=None):
    return [(fname or sub + (".abs" if sub.startswith(("P06", "P11", "P15a", "P15d")) else ".ab1"), [sub])]

# ---- P01
add("P01a-1", "P01a", one("P01a"), {"zval": "-13"})
add("P01a-2", "P01a", one("P01a"), {"zval": "41"})
add("P01b-1", "P01b", one("P01b"), {"left": L69(5), "sval": L69(7, 8)})
add("P01b-2", "P01b", one("P01b"), {"left": L69(4, -1, 9), "sval": "[]"})
add("P01c-1", "P01c", one("P01c"), {"pfx": "3;4"})
add("P01c-2", "P01c", one("P01c"), {"pfx": "-2"})

# ---- P02
P02B = ["P02b.R1R2R3", "P02b.R1R3R2", "P02b.R2R1R3", "P02b.R2R3R1", "P02b.R3R1R2", "P02b.R3R2R1"]
for v, (a, b, c) in {"P02-V1": (12, 5, 2), "P02-V2": (20, 7, 10), "P02-V3": (0, 1, 1)}.items():
    s = {"r1sum": str(a), "r3add": str(b), "r3sum": str(c)}
    add(v, "P02a", one("P02a"), s)
    add(v, "P02b", [("P02b.ab1", P02B)], s)
    add(v, "P02c", one("P02c"), s)

# ---- P03
add("P03a-1", "P03a", one("P03a"), {"ca": "[]", "cb": L69(7, -2)})
add("P03a-2", "P03a", one("P03a"), {"ca": L69(4, 4, 9), "cb": "[]"})
add("P03b-1", "P03b", one("P03b"), {"cc": L69(5, 6, 7)})
add("P03b-2", "P03b", one("P03b"), {"cc": "[]"})
add("P03c-1", "P03c", one("P03c"), {"ca": L69(2), "cc": L69(1, 2, 3)})
add("P03c-2", "P03c", one("P03c"), {"ca": L69(8, 9), "cc": L69(8, 9)})
add("P03d-1", "P03d", one("P03d"), {"cb": L69(2, 3), "cc": L69(1, 2, 3)})
add("P03d-2", "P03d", one("P03d"), {"cb": L69(1), "cc": L69(1, 2, 3)})
add("P03e-1", "P03e", one("P03e"), {"ra": L69(6, -1, 6, 0)})
add("P03e-2", "P03e", one("P03e"), {"ra": "[]"})
add("P03f-1", "P03f", one("P03f"), {"rb": L69(9)})
add("P03f-2", "P03f", one("P03f"), {"rb": L69(2, 7, 7, 5, 1)})

# ---- P04
add("P04a-1", "P04a", one("P04a"), {"xval": "6"})
add("P04a-2", "P04a", one("P04a"), {"xval": "-4"})
add("P04b-1", "P04b", one("P04b"), {"xval": "0"})
add("P04b-2", "P04b", one("P04b"), {"xval": A})
add("P04c-1", "P04c", one("P04c"), {"sq": L69(*[A] * 5)})
add("P04c-2", "P04c", one("P04c"), {"sq": L69(A, 0, A)})
add("P04e-1", "P04e", one("P04e"), {"sq": L69(*[A] * 7)})
add("P04e-2", "P04e", one("P04e"), {"sq": L69(A, A, A, 0)})

# ---- P05 (pick's facts are vocabulary, unchanged)
add("P05a-1", "P05a", one("P05a"), {"gtk": "0", "nek": "3"})
add("P05a-2", "P05a", one("P05a"), {"gtk": "2", "nek": "1"})
add("P05b-1", "P05b", one("P05b"), {"gtk": "2"})
add("P05b-2", "P05b", one("P05b"), {"gtk": "3"})
add("P05c-1", "P05c", one("P05c"), {"xeq2": "2", "xeq3": "3"})
add("P05c-2", "P05c", one("P05c"), {"xeq2": "0", "xeq3": "1"})

# ---- P06 (1990 notation: no negative integer literal)
NEG90 = ("the 1990 notation (.abs) has no negative integer literal: `check` rejects `-` "
         "(\"`-` is not in the notation\"), and the notation has no arithmetic to form one; "
         "the block cannot represent {v}")
add("P06a-1", "P06a", one("P06a"), None, NEG90.format(v="-3 (nk1 = xk2 = -3)"))
add("P06a-2", "P06a", one("P06a"), {"nk1": "0", "xk2": "5"})
add("P06b-1", "P06b", one("P06b"), {"xk1": "4", "nk2": "4"})
add("P06b-2", "P06b", one("P06b"), None, NEG90.format(v="-1 (xk1 = -1)"))
add("P06c-1", "P06c", one("P06c"), {"nk1": "8", "xk2": "3"})
add("P06c-2", "P06c", one("P06c"), None, NEG90.format(v="-2 (nk1 = xk2 = -2)"))
for v, (s1, s2) in {"P06d-1": ((5, 3, 5, 8, 1), (1, 5)), "P06d-2": ((2, 4), (4, 2, 9))}.items():
    add(v, "P06d", [("P06d.abs", ["P06d"]), ("variants/P06d.set.abs", ["P06d"])],
        {"s1v": L90(*s1), "s2v": L90(*s2)})
add("P06e1-1", "P06e1", one("P06e1"), {"who": "'SMITH'"})
add("P06e1-2", "P06e1", one("P06e1"), {"who": "'C101'"})
add("P06e2-1", "P06e2", one("P06e2"), {"who": "'BROWN'"})
add("P06e2-2", "P06e2", one("P06e2"), {"who": "'C301'"})

# ---- P07
P07A = [("P07a.ab1", ["P07a"])] + [("P07a.%s.ab1" % o, ["P07a.%s" % o]) for o in ("132", "213", "231", "312", "321")]
add("P07a-1", "P07a", P07A, {"r1sum": "-4", "r2sum": "6", "r3val": "10"})
add("P07a-2", "P07a", P07A, {"r1sum": "20", "r2sum": "20", "r3val": "-5"})
add("P07b-1", "P07b", one("P07b"), {"bsum": "3", "bdiff": "-9"})
add("P07b-2", "P07b", one("P07b"), {"bsum": "10", "bdiff": "3"})
add("P07c-1", "P07c", one("P07c"), {"csum": "-6"})
add("P07c-2", "P07c", one("P07c"), {"csum": "0"})
add("P07d-1", "P07d", one("P07d"), {"uval": "-3", "vval": "12"})
add("P07d-2", "P07d", one("P07d"), {"uval": "0", "vval": "0"})
add("P07e-1", "P07e", one("P07e"), {"uval": "5", "vval": "-35"})
add("P07e-2", "P07e", one("P07e"), {"uval": "0", "vval": "4"})
add("P07f-1", "P07f", one("P07f"), {"fsum1": "-3", "fsum2": "4"})
add("P07f-2", "P07f", one("P07f"), {"fsum1": "7", "fsum2": "7"})
add("P07g-1", "P07g", one("P07g"), {"gsq": "0"})
add("P07g-2", "P07g", one("P07g"), {"gsq": "50"})

# ---- P08
add("P08a-1", "P08a", one("P08a"), {"pfx": "-8"})
add("P08a-2", "P08a", one("P08a"), {"pfx": "3;4"})
P08C = [("P08c.ab1", ["P08c"]), ("variants/P08c.redefine.ab1", ["P08c"])]
add("P08c-1", "P08c", P08C, {"rs": L69(7, -3, 7), "r1p": "[]", "r1r": "[]"})
add("P08c-2", "P08c", P08C, {"rs": L69(5), "r1p": "[]", "r1r": "[]"})

# ---- P09
P09A = [("P09a.ab1", ["P09a.AB", "P09a.BA"]), ("variants/P09a.AB.or.ab1", ["P09a.AB"]),
        ("variants/P09a.BA.or.ab1", ["P09a.BA"])]
add("P09a-1", "P09a", P09A, {"ra": L69(4, -4)})
add("P09a-2", "P09a", P09A, {"ra": L69(0, 0, 9, 1)})
P09B = [("P09b.ab1", ["P09b"]), ("variants/P09b.or.ab1", ["P09b"])]
add("P09b-1", "P09b", P09B, {"ak1": "5", "ak2": "5", "bk": "-2"})
add("P09b-2", "P09b", P09B, {"ak1": "0", "ak2": "-1", "bk": "8"})
add("P09c-1", "P09c", one("P09c"), {"gk": "-1"})
add("P09c-2", "P09c", one("P09c"), {"gk": "4"})
add("P09d-1", "P09d", one("P09d"), {"gk": "-5"})
add("P09d-2", "P09d", one("P09d"), {"gk": "10"})
add("P09e-1", "P09e", one("P09e"), {"ek1": "3", "ek2": "3"})
add("P09e-2", "P09e", one("P09e"), {"ek1": "1", "ek2": "2"})

# ---- P10
add("P10a-1", "P10a", one("P10a"), {"c1": "-4", "c2": "12", "c3": "0"})
add("P10a-2", "P10a", one("P10a"), {"c1": "3", "c2": "-9", "c3": "25"},
    "b becomes b - 9 read as b + c2 with c2 = -9 (the program's stage 2 is bv2 = bv1 + c2)")
add("P10b-1", "P10b", one("P10b"), {"dk": "3", "c1": "-4", "c2": "12", "c3": "0"})
add("P10b-2", "P10b", one("P10b"), {"dk": "-1", "c1": "3", "c2": "-9", "c3": "25"},
    "b becomes b - 9 read as b + c2 with c2 = -9 (the program's stage 3 is bv2 = bv1 + c2)")
add("P10c-1", "P10c", one("P10c"), {"c1": "6", "dk": "3", "c2": "1", "c3": "-2"})
add("P10c-2", "P10c", one("P10c"), {"c1": "-5", "dk": "2", "c2": "20", "c3": "4"})
add("P10d-1", "P10d", one("P10d"), {"gtk": "5"})
add("P10d-2", "P10d", one("P10d"), {"gtk": "2"})

# ---- P11
GELO = ("the block holds gelo, the one value of pick's facts below k, written as not(x = gelo) in the stage text; "
        "{k}, so no single value can encode x >= {kk} without changing the text")
add("P11a-1", "P11a", [("variants/P11a.ne.abs", ["P11a"])], None,
    GELO.format(k="with k = 3 two facts (1, 2) are below k", kk=3))
add("P11a-2", "P11a", [("variants/P11a.ne.abs", ["P11a"])], None,
    GELO.format(k="with k = 4 all three facts (1, 2, 3) are below k", kk=4))
add("P11b-1", "P11b", [("variants/P11b.ne.abs", ["P11b"])], None,
    GELO.format(k="with k = 1 no fact is below k (the encoding has no value to give)", kk=1))
add("P11b-2", "P11b", [("variants/P11b.ne.abs", ["P11b"])], None,
    GELO.format(k="with k = 3 two facts (1, 2) are below k", kk=3))
add("P11c-1", "P11c", one("P11c"), {"nek": "3"})
add("P11c-2", "P11c", one("P11c"), {"nek": "2"})
add("P11d-1", "P11d", one("P11d"), {"nek": "2"})
add("P11d-2", "P11d", one("P11d"), {"nek": "3"})

# ---- P12 (accept's facts per n, in the variant's presentation order)
def rep(x, k): return [x] * k
for n in (8, 12, 16):
    h = n // 2
    def P(sub): return [("%s.n%d.ab1" % (sub, n), ["%s.n%d.all" % (sub, n), "%s.n%d.any" % (sub, n)])]
    add("P12a-1", "P12a", P("P12a"), {"acc1": "[]", "acc2": L69(R, *rep(Lq, n - 1))})
    add("P12a-2", "P12a", P("P12a"), {"acc1": L69(*(rep(Lq, h) + rep(R, h))), "acc2": L69(R, R)})
    add("P12b-1", "P12b", P("P12b"), {"acc1": L69(Lq, R)})
    add("P12b-2", "P12b", P("P12b"), {"acc1": L69(*rep(R, n + 1))})
    add("P12c-1", "P12c", P("P12c"), {"acc1": L69(*(rep(R, n - 1) + [Lq]))})
    add("P12c-2", "P12c", P("P12c"), {"acc1": L69(*rep(R, n - 1))})
    add("P12d-1", "P12d", P("P12d"), {"acc1": L69(*(rep(Lq, n - 1) + [R]))})
    add("P12d-2", "P12d", P("P12d"), {"acc1": L69(*rep(Lq, n - 1))})

# ---- P13: the variant moves both ends of the range
P13N = [100, 1000, 10000, 100000]
P13AD = ("the variant poses range(m, m + n - 1, s); the block holds only the start (rk), and the end is the "
         "harness's parameter n written in the stage text, range(rk, n, s): substituting rk alone would pose "
         "range(m, n, s), not the variant's query")
P13EF = ("no constants block: the sequence's start (1) and end (n) are in upto's definition and the stage text "
         "(upto(n, [], s)); the variant's sequence from m to m + n - 1 cannot be given by substitution")
for v in ("P13-V1", "P13-V2"):
    for sub in ("P13a", "P13b", "P13c", "P13d"):
        insts = ["%s.n%d" % (sub, n) for n in P13N]
        add(v, sub, [(sub + ".ab1", insts), ("variants/%s.eq.ab1" % sub, insts)], None, P13AD)
    for sub in ("P13e", "P13f"):
        add(v, sub, [(sub + ".ab1", ["%s.n%d" % (sub, n) for n in P13N])], None, P13EF)

# ---- P14: the variant changes which messages are reads
P14R = ("the variant changes which stages carry READ messages ({v}); the block holds only the INC atoms "
        "of {s}, and every READ message (['read';r1], ...) is written in the stage text, so the block cannot "
        "give a READ where the program has an INC, or an INC where it has a READ")
for v, desc in (("P14-V1", "READ at stages 1, 5, 6"), ("P14-V2", "READ at stages 2, 3, 7")):
    add(v, "P14a", one("P14a"), None, P14R.format(v=desc, s="stages 1, 2 and 4"))
    add(v, "P14b", one("P14b"), None, P14R.format(v=desc, s="messages 1, 2 and 4 of the sequence"))
    add(v, "P14c", one("P14c"), None, P14R.format(v=desc, s="stages 1, 2, 4 and 6"))

# ---- P15
for v, (ma, mb) in {"P15a-1": ((5,), (6, 7, 8)), "P15a-2": ((7, 3), ())}.items():
    s = {"ma": L90(*ma), "mb": L90(*mb)}
    add(v, "P15a1", one("P15a1"), s)
    add(v, "P15a2", one("P15a2"), s)
for v, k in {"P15b-1": -6, "P15b-2": 0}.items():
    s = {"bs": L69(k), "pk": str(k)}
    add(v, "P15b", one("P15b"), s)
    add(v, "P15b2", one("P15b2"), s)
add("P15c-1", "P15c", one("P15c"), {"ga": "'b'", "gb": "'c'"})
add("P15c-2", "P15c", one("P15c"), {"ga": "'a'", "gb": "'a'"})
P15D = ("the variant's stages are {v}; the program's stages are request, request, release, the kind of each "
        "written in the stage text (request(rq1, ...), request(rq2, ...), release(rl3, ...)); the block holds "
        "only the atoms, so it cannot change a stage's kind")
add("P15d-1", "P15d", one("P15d"), None, P15D.format(v="a requests, a releases, b requests"))
add("P15d-2", "P15d", one("P15d"), None, P15D.format(v="c requests, b requests, a requests"))

# ---- P16
NS = [100, 1000, 10000]
P16A = ("the variant's stage 2 fact is on {u}; the program's stage 2 is x{{j}} = xjk with j = n/2 written in the "
        "stage text; the block holds only the value, not which unknown it is given to")
for v, u in (("P16a-1", "x_n (x_n = -3)"), ("P16a-2", "x_1 (x_1 = 17)")):
    for n in NS:
        progs = [("P16a.n%d.%s.ab1" % (n, o), ["P16a.n%d.%s" % (n, o)]) for o in ("ascending", "descending", "interleaved")]
        add(v, "P16a", progs, None, P16A.format(u=u).replace("{j}", str(n // 2)))
P16B = ("the variant's stage 3 is total = {k}; the program's stage 3 is x1 = bk, the unknown x1 written in the "
        "stage text; the block holds only the value, not which unknown it is given to")
for v, k in (("P16b-1", 0), ("P16b-2", 1)):
    for n in NS:
        add(v, "P16b", [("P16b.n%d.ab1" % n, ["P16b.n%d" % n])], None, P16B.format(k=k))
P16C = ("the program's stages 2 and 3 are x1 = ck2 and y1 = ck3, the unknowns written in the stage text; "
        "the variant gives {v}, so the block cannot hold it")
for v, d in (("P16c-1", "x_n = 0 and y_n = -5 (neither on x_1 or y_1)"),
             ("P16c-2", "x_1 = -9 (which ck2 could hold) and y_j = 0 with j = n/2 (not y_1)")):
    for n in NS:
        add(v, "P16c", [("P16c.n%d.ab1" % n, ["P16c.n%d" % n])], None, P16C.format(v=d))
for n in NS:
    add("P16d-1", "P16d", [("P16d.n%d.ab1" % n, ["P16d.n%d" % n])], {"dk2": "0", "dk3": str(n - 1)})
    add("P16d-2", "P16d", [("P16d.n%d.ab1" % n, ["P16d.n%d" % n])], {"dk2": "4", "dk3": "3"})
P16D2 = ("no constants block: the program's last stage is the relation x{n} = x1 written in the stage text; "
         "the variant replaces it by {r}, a different relation between unknowns, which no constant holds")
for v, r in (("P16d2-1", "x_n = y_n"), ("P16d2-2", "x_n = x_2")):
    for n in NS:
        add(v, "P16d2", [("P16d2.n%d.ab1" % n, ["P16d2.n%d" % n])], None, P16D2.format(n=n, r=r))


# ---------------------------------------------------------------- substitution
LINE = re.compile(r"^(\s*)([A-Za-z_][A-Za-z0-9_-]*)(\s*=\s*)(.*?)(\s*%.*)?$")

def substitute(text, subs, where):
    lines = text.split("\n")
    b = [i for i, l in enumerate(lines) if "CONSTANTS BEGIN" in l]
    e = [i for i, l in enumerate(lines) if "CONSTANTS END" in l]
    if len(b) != 1 or len(e) != 1 or b[0] >= e[0]:
        raise SystemExit("%s: no single constants block" % where)
    seen = set()
    for i in range(b[0] + 1, e[0]):
        l = lines[i]
        if l.strip() == "" or l.lstrip().startswith("%"):
            continue
        m = LINE.match(l)
        if not m:
            raise SystemExit("%s: block line not NAME = VALUE: %r" % (where, l))
        name = m.group(2)
        if name in subs:
            if name in seen:
                raise SystemExit("%s: %s twice" % (where, name))
            seen.add(name)
            lines[i] = l[:m.start(4)] + subs[name] + l[m.end(4):]
    missing = set(subs) - seen
    if missing:
        raise SystemExit("%s: names not in the block: %s" % (where, sorted(missing)))
    new = "\n".join(lines)
    # verify: nothing outside the block changed, and inside only the values
    old = text.split("\n"); nl = new.split("\n")
    assert len(old) == len(nl)
    for i, (x, y) in enumerate(zip(old, nl)):
        if x != y:
            assert b[0] < i < e[0], where
            mx, my = LINE.match(x), LINE.match(y)
            assert mx.group(1, 2, 3, 5) == my.group(1, 2, 3, 5), where
    return new

def main():
    rows, written = [], []
    for (variant, prob, sub, prog, insts, subs, note) in entries:
        for cfg in CONFIGS:
            src = os.path.join(CLONE, "programs/absys", cfg, prog)
            if not os.path.isfile(src):
                raise SystemExit("missing program " + src)
            repo_path = "programs/absys/%s/%s" % (cfg, prog)
            outrel = ""
            if subs is not None:
                with open(src, "rb") as f:
                    raw = f.read()
                text = raw.decode("utf-8")
                new = substitute(text, subs, repo_path)
                outrel = "programs/%s/%s/%s" % (cfg, variant, prog)
                dst = os.path.join(OUT, outrel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as f:
                    f.write(new.encode("utf-8"))
                written.append(outrel)
                status = "substituted"
                n = note or ", ".join("%s = %s" % kv for kv in subs.items())
                if note:
                    n = ", ".join("%s = %s" % kv for kv in subs.items()) + "; " + note
            else:
                status = "cannot substitute"
                n = note
            for inst in insts:
                rows.append([variant, cfg, prob, sub, inst, repo_path, outrel, status, n])
    with open(os.path.join(OUT, "manifest.tsv"), "w") as f:
        f.write("\t".join(["variant", "configuration", "problem", "subproblem", "instance", "program",
                           "substituted", "status", "note"]) + "\n")
        for r in rows:
            assert all("\t" not in c and "\n" not in c for c in r)
            f.write("\t".join(r) + "\n")
    with open(os.path.join(OUT, "substitutions.json"), "w") as f:
        json.dump(sorted(set(written)), f, indent=0)
    from collections import Counter
    print("rows", len(rows), Counter(r[7] for r in rows))
    print("files written", len(set(written)))
    print("variants", len({e[0] for e in entries}))

main()
